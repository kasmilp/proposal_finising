# -*- coding: utf-8 -*-
"""Generator PPT Seminar Proposal Tesis S2 — Edisi Fokus Konsep & Letak Kontribusi.

Prinsip desain (sesuai petunjuk `pembelajaran_proposal/novelty/05_LETAK_NOVELTY.md`,
`06_SEMINAR_TANYA_JAWAB.md`, dan `daftar_istilah_baku.md`):
  1. Fokus pada KONSEP, logika sebab-akibat, dan visual — TANPA dinding rumus.
  2. Menunjukkan LETAK KONTRIBUSI secara tajam: memisahkan secara tegas antara
     komponen yang diadopsi (bukan novelty) dan titik sambung yang diklaim.
  3. Mengakui batasan & rencana bukti (termasuk ablasi) secara jujur.
  4. 100% sinkron dengan `proposal_baru.docx` (Opsi B: 19 sesi, ~106 jam efektif,
     896.721 probe lintas FO, Starlink A, dan Starlink B).

Run:  python presentasi_ppt/build_ppt_konsep.py
Out:  presentasi_ppt/Presentasi_Seminar_Proposal_2026.pptx
"""
import os

from PIL import Image, ImageDraw
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

BASE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(BASE)
ASSETS = os.path.join(BASE, "assets_sempro")
IMG_G = os.path.join(ROOT, "G")
IMG_NOV = os.path.join(ROOT, "pemetaan_novelty", "diagram")
OUT = os.path.join(BASE, "Presentasi_Seminar_Proposal_2026.pptx")

# ---------------------------------------------------------------------------
# Palette: Unhas Crimson Editorial (Clean Warm Ivory + Deep Crimson + Obsidian)
# ---------------------------------------------------------------------------
IVORY = "FAF9F6"
WHITE = "FFFFFF"
MIST = "F1F2F4"
BORDER = "E1DFDA"

CRIMSON = "8B1E24"
CRIMSON_DARK = "5E1216"
CRIMSON_SOFT = "F4DDDD"
CRIMSON_PALE = "FBF2F2"

OBSIDIAN = "161B22"
SLATE = "424D59"
MUTED = "76828E"

STEEL = "1B4D7A"
STEEL_PALE = "EDF3F9"
EMERALD = "1B6B4F"
EMERALD_PALE = "ECF6F1"
GOLD = "B07B22"
GOLD_PALE = "FBF5E8"
GOLD_LIGHT = "E8C37A"

FONT = "Segoe UI"
MONO = "Consolas"

SW, SH = 13.333, 7.5
MX = 0.62
TOTAL = 12


def rgb(hx):
    return RGBColor.from_string(hx)


def ensure_cover_assets():
    os.makedirs(ASSETS, exist_ok=True)
    panel_path = os.path.join(ASSETS, "cover_panel.png")
    close_path = os.path.join(ASSETS, "closing_bg.png")

    if not os.path.exists(panel_path):
        W, H = 920, 1500
        im = Image.new("RGB", (W, H), (22, 27, 34))
        dr = ImageDraw.Draw(im, "RGBA")
        for y in range(H):
            t = y / float(H)
            r = int(22 + (94 - 22) * (t ** 1.35))
            g = int(27 + (18 - 27) * (t ** 1.20))
            b = int(34 + (22 - 34) * (t ** 1.15))
            dr.line([(0, y), (W, y)], fill=(r, g, b, 255))
        for rad in (260, 420, 610, 820):
            dr.ellipse([W - rad, int(H * 0.68) - rad, W + rad, int(H * 0.68) + rad],
                       outline=(232, 195, 122, 34), width=2)
        im.save(panel_path)

    if not os.path.exists(close_path):
        CW, CH = 1600, 900
        cim = Image.new("RGB", (CW, CH), (22, 27, 34))
        cdr = ImageDraw.Draw(cim, "RGBA")
        for x in range(CW):
            t = x / float(CW)
            r = int(22 + (98 - 22) * (t ** 1.6))
            g = int(27 + (18 - 27) * (t ** 1.3))
            b = int(34 + (22 - 34) * (t ** 1.3))
            cdr.line([(x, 0), (x, CH)], fill=(r, g, b, 255))
        for rad in (240, 440, 680, 940):
            cdr.ellipse([CW - rad + 80, CH - rad + 80, CW + rad + 80, CH + rad + 80],
                        outline=(232, 195, 122, 28), width=2)
        cim.save(close_path)

    return panel_path, close_path


# ---------------------------------------------------------------------------
# Layout primitives
# ---------------------------------------------------------------------------
def set_bg(slide, color):
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = rgb(color)


def rect(slide, x, y, w, h, fill=WHITE, line=None, radius=0.0, line_w=0.75):
    st = MSO_SHAPE.ROUNDED_RECTANGLE if radius > 0 else MSO_SHAPE.RECTANGLE
    shp = slide.shapes.add_shape(st, Inches(x), Inches(y), Inches(w), Inches(h))
    if radius > 0:
        shp.adjustments[0] = radius
    if fill is None:
        shp.fill.background()
    else:
        shp.fill.solid()
        shp.fill.fore_color.rgb = rgb(fill)
    if line is None:
        shp.line.fill.background()
    else:
        shp.line.color.rgb = rgb(line)
        shp.line.width = Pt(line_w)
    shp.shadow.inherit = False
    shp.text_frame.text = ""
    return shp


def text(slide, x, y, w, h, s, size=11, color=OBSIDIAN, bold=False, italic=False,
         font=FONT, align=PP_ALIGN.LEFT, valign=MSO_ANCHOR.TOP, ls=1.10, spacing=None):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.auto_size = None
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = Inches(0)
    tf.vertical_anchor = valign
    p = tf.paragraphs[0]
    p.alignment = align
    p.line_spacing = ls
    r = p.add_run()
    r.text = s
    r.font.size = Pt(size)
    r.font.bold = bold
    r.font.italic = italic
    r.font.name = font
    r.font.color.rgb = rgb(color)
    if spacing is not None:
        r._r.get_or_add_rPr().set("spc", str(spacing))
    return tb


def bullets(slide, x, y, w, h, lines, size=9.6, color=SLATE, font=FONT,
            ls=1.20, sa=5.0, bold=False, prefix="▪ "):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.auto_size = None
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = Inches(0)
    for i, ln in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.line_spacing = ls
        p.space_after = Pt(sa)
        r = p.add_run()
        r.text = (prefix + ln) if prefix else ln
        r.font.size = Pt(size)
        r.font.bold = bold
        r.font.name = font
        r.font.color.rgb = rgb(color)
    return tb


def badge(slide, x, y, w, h, label, fill=CRIMSON, fg=WHITE, size=8.4):
    shp = rect(slide, x, y, w, h, fill=fill, radius=0.45)
    tf = shp.text_frame
    tf.word_wrap = False
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = Inches(0)
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    r = p.add_run()
    r.text = label
    r.font.size = Pt(size)
    r.font.bold = True
    r.font.name = FONT
    r.font.color.rgb = rgb(fg)
    return shp


def picture_fit(slide, path, x, y, max_w, max_h, caption=None, framed=True, pad=0.07):
    with Image.open(path) as im:
        iw, ih = im.size
    ratio = iw / float(ih)
    w, h = max_w, max_w / ratio
    if h > max_h:
        h, w = max_h, max_h * ratio
    cx = x + (max_w - w) / 2.0
    cy = y + (max_h - h) / 2.0
    if framed:
        rect(slide, cx - pad, cy - pad, w + 2 * pad, h + 2 * pad, fill=WHITE, line=BORDER, radius=0.03)
    slide.shapes.add_picture(path, Inches(cx), Inches(cy), width=Inches(w), height=Inches(h))
    if caption:
        text(slide, cx - pad, cy + h + pad + 0.04, w + 2 * pad, 0.24, caption,
             size=7.9, color=MUTED, italic=True, align=PP_ALIGN.CENTER)
    return cx, cy, w, h


def chrome(slide, section, title, subtitle, num):
    set_bg(slide, IVORY)
    rect(slide, 0, 0, SW, 0.06, fill=BORDER)
    rect(slide, 0, 0, SW * (num / float(TOTAL)), 0.06, fill=CRIMSON)

    text(slide, MX, 0.22, 6.5, 0.22, section.upper(), size=8.4, color=CRIMSON, bold=True, spacing=130)
    text(slide, MX, 0.44, 11.4, 0.46, title, size=21.5, color=OBSIDIAN, bold=True, ls=1.02)
    text(slide, MX, 0.94, 11.4, 0.36, subtitle, size=9.8, color=SLATE, ls=1.10)

    text(slide, SW - MX - 1.1, 0.22, 1.1, 0.26, f"{num:02d} / {TOTAL:02d}",
         size=9.2, color=MUTED, bold=True, font=MONO, align=PP_ALIGN.RIGHT)
    rect(slide, MX, 1.38, SW - 2 * MX, 0.015, fill=BORDER)

    rect(slide, MX, 7.08, SW - 2 * MX, 0.012, fill=BORDER)
    text(slide, MX, 7.14, 9.6, 0.24,
         "Seminar Proposal Tesis S2 · Kasmil Papalia (D082252011) · Magister Teknik Informatika · Universitas Hasanuddin",
         size=7.8, color=MUTED)
    text(slide, SW - MX - 2.4, 7.14, 2.4, 0.24, "Fokus Konsep & Kontribusi",
         size=7.8, color=CRIMSON, bold=True, align=PP_ALIGN.RIGHT)


def clean_table(slide, x, y, w, col_w, headers, rows, hdr_fill=OBSIDIAN,
                hdr_fg=WHITE, row_h=0.36, sz=8.5, hi_row=None, mono_cols=None):
    mono_cols = mono_cols or set()
    rect(slide, x, y, w, 0.32, fill=hdr_fill)
    cx = x + 0.08
    for htxt, cw in zip(headers, col_w):
        text(slide, cx, y + 0.06, cw - 0.08, 0.20, htxt, size=7.8, color=hdr_fg, bold=True)
        cx += cw
    yy = y + 0.33
    for i, rvals in enumerate(rows):
        bg = CRIMSON_PALE if (hi_row is not None and i == hi_row) else (WHITE if i % 2 == 0 else MIST)
        rect(slide, x, yy, w, row_h, fill=bg, line=BORDER, line_w=0.5)
        cx = x + 0.08
        for j, (val, cw) in enumerate(zip(rvals, col_w)):
            is_hi = hi_row is not None and i == hi_row
            col = CRIMSON if (is_hi and j > 0) else (OBSIDIAN if j == 0 else SLATE)
            text(slide, cx, yy + 0.05, cw - 0.08, row_h - 0.08, val,
                 size=sz, color=col, bold=(j == 0 or is_hi),
                 font=(MONO if j in mono_cols else FONT))
            cx += cw
        yy += row_h
    return yy


# ---------------------------------------------------------------------------
# Slide 1 — Sampul (Dengan 1 Kalimat Tesis Pembuka)
# ---------------------------------------------------------------------------
def slide_01_cover(prs, panel_path):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    set_bg(s, IVORY)

    panel_x = 8.82
    s.shapes.add_picture(panel_path, Inches(panel_x), 0, width=Inches(SW - panel_x), height=Inches(SH))
    rect(s, panel_x - 0.04, 0, 0.04, SH, fill=GOLD)
    rect(s, 0, 0, 0.16, SH, fill=CRIMSON)

    badge(s, 0.78, 0.78, 3.05, 0.32, "SEMINAR PROPOSAL TESIS S2", fill=CRIMSON_PALE, fg=CRIMSON, size=8.6)
    text(s, 0.78, 1.26, 7.65, 2.25,
         "Pengembangan Histeresis\nAsimetris Sekuensial untuk\nPenyesuaian Rasio Dinamis\nMulti-WAN FO & Satelit LEO",
         size=28.5, color=OBSIDIAN, bold=True, ls=1.02)

    rect(s, 0.78, 3.68, 1.45, 0.05, fill=CRIMSON)
    # 1-sentence thesis hook (per 05_LETAK_NOVELTY.md §5.4)
    rect(s, 0.78, 3.88, 7.55, 1.06, fill=WHITE, line=BORDER, radius=0.05)
    rect(s, 0.78, 3.88, 0.06, 1.06, fill=CRIMSON)
    text(s, 0.98, 3.98, 7.20, 0.86,
         "Inti gagasan: menurunkan besar asimetri ambang evakuasi dan pemulihan dari konsekuensi "
         "komitmen per-koneksi serta headroom kapasitas, lalu menerjemahkannya ke rasio hash "
         "sadar risiko bersama dengan perubahan pemetaan minimal (studi kasus PCC MikroTik).",
         size=10.2, color=SLATE, ls=1.20)

    rect(s, 0.78, 5.20, 7.55, 0.015, fill=BORDER)
    text(s, 0.78, 5.38, 3.65, 0.22, "PENYUSUN", size=7.8, color=CRIMSON, bold=True, spacing=120)
    text(s, 0.78, 5.62, 3.65, 0.28, "Kasmil Papalia", size=13.0, color=OBSIDIAN, bold=True)
    text(s, 0.78, 5.92, 3.65, 0.24, "NIM D082252011", size=9.6, color=SLATE, font=MONO)

    text(s, 4.55, 5.38, 3.85, 0.22, "PEMBIMBING I", size=7.8, color=CRIMSON, bold=True, spacing=120)
    text(s, 4.55, 5.62, 3.85, 0.30, "Dr. Eng. Ady Wahyudi Paundu, S.T., M.T.", size=11.2, color=OBSIDIAN, bold=True)
    text(s, 4.55, 5.92, 3.85, 0.24, "Departemen Teknik Informatika · Unhas", size=9.2, color=SLATE)

    text(s, 0.78, 6.66, 7.60, 0.34,
         "Program Studi Magister Teknik Informatika · Fakultas Teknik · Universitas Hasanuddin · Gowa, 2026",
         size=8.6, color=MUTED)

    logo_p = os.path.join(ASSETS, "logo_unhas.png")
    rect(s, 10.34, 0.84, 1.48, 1.72, fill=WHITE, radius=0.10)
    s.shapes.add_picture(logo_p, Inches(10.50), Inches(0.96), height=Inches(1.48))

    text(s, 9.24, 2.94, 3.68, 0.24, "ALUR PRESENTASI", size=8.4, color=GOLD_LIGHT, bold=True, spacing=140)
    rect(s, 9.24, 3.24, 3.60, 0.015, fill="4A3B3D")
    agenda = [
        ("01", "Masalah Nyata & Konteks Lapangan"),
        ("02", "Posisi Penelitian & Celah Literatur"),
        ("03", "Letak Kontribusi & Batas Klaim"),
        ("04", "Konsep Kerja & Adaptasi Headroom"),
        ("05", "Bukti Pengamatan 106 Jam (3 WAN)"),
        ("06", "Hipotesis, Pengujian, & Jadwal NDLC"),
    ]
    yy = 3.44
    for num, lbl in agenda:
        text(s, 9.24, yy, 0.44, 0.28, num, size=9.4, color=GOLD_LIGHT, bold=True, font=MONO)
        text(s, 9.72, yy, 3.22, 0.28, lbl, size=9.6, color=WHITE)
        yy += 0.44

    badge(s, 9.24, 6.46, 3.55, 0.36, "Konsep · Kontribusi · Bukti Nyata", fill=CRIMSON, fg=WHITE, size=8.8)


# ---------------------------------------------------------------------------
# Slide 2 — Masalah Nyata di Lapangan (Bab 1.1)
# ---------------------------------------------------------------------------
def slide_02_problem_reality(prs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    chrome(s, "01 · Masalah Nyata",
           "Rasio PCC statis gagal pada jaringan multi-WAN heterogen FO–LEO",
           "Pengamatan di RT/RW Net Desa Waeura (1 FO + 2 Starlink): masalah inti bukan sekadar "
           "deteksi gangguan, melainkan mengatur kehati-hatian keputusan.", 2)

    # Top 3 empirical evidence cards
    cards = [
        ("174 vs 82 Mbps", "Beban puncak melampaui FO",
         "FO saja tak cukup pada jam sibuk (rerata 110 Mbps); jalur LEO wajib aktif.", CRIMSON),
        ("0,57 – 0,78", "Starlink A & B jatuh bersamaan",
         "Berbagi cuaca & konstelasi (SRLG), bukan cadangan saling independen.", STEEL),
        ("57% dari FO", "FO juga bisa terdegradasi",
         "Pada 17–18 Nov mayoritas siklus buruk dari FO; tak ada jalur selalu sehat.", GOLD),
    ]
    kx = MX
    for big, ttl, desc, col in cards:
        rect(s, kx, 1.56, 3.88, 1.38, fill=WHITE, line=BORDER, radius=0.05)
        rect(s, kx, 1.56, 3.88, 0.06, fill=col)
        text(s, kx + 0.18, 1.70, 3.52, 0.38, big, size=18.5, color=col, bold=True, font=MONO)
        text(s, kx + 0.18, 2.14, 3.52, 0.24, ttl, size=9.2, color=OBSIDIAN, bold=True)
        text(s, kx + 0.18, 2.40, 3.52, 0.44, desc, size=8.2, color=SLATE, ls=1.12)
        kx += 4.10

    # Bottom left: Konsep Komitmen Per-Koneksi (plain conceptual!)
    rect(s, MX, 3.14, 5.78, 3.74, fill=WHITE, line=BORDER, radius=0.05)
    rect(s, MX, 3.14, 0.07, 3.74, fill=OBSIDIAN)
    text(s, 0.86, 3.30, 5.3, 0.24, "MENGAPA KEPUTUSAN RASIO PCC BERSIFAT MENGIKAT?",
         size=8.6, color=CRIMSON, bold=True, spacing=80)
    bullets(s, 0.86, 3.64, 5.32, 2.34, [
        "PCC + NAT mengikat tiap koneksi baru pada jalur awalnya hingga sesi selesai.",
        "Ubah rasio hanya berlaku bagi koneksi baru; koneksi lama tetap tertambat.",
        "Pulih terlalu cepat menambat koneksi baru di jalur rusak (kerugian panjang).",
        "Persoalan inti: seberapa asimetris ambang evakuasi dan pemulihan seharusnya?",
    ], size=9.6, color=SLATE, ls=1.24, sa=7)
    rect(s, 0.86, 6.22, 5.30, 0.48, fill=OBSIDIAN, radius=0.06)
    text(s, 1.02, 6.32, 4.98, 0.28,
         "Fokus penelitian: menentukan ambang keputusan yang terukur, bukan tebakan heuristik.",
         size=8.8, color=GOLD_LIGHT, bold=True)

    # Bottom right: Studi Pendahuluan 5 sesi (~45 jam)
    rect(s, 6.60, 3.14, 6.11, 3.74, fill=WHITE, line=BORDER, radius=0.05)
    rect(s, 6.60, 3.14, 0.07, 3.74, fill=CRIMSON)
    text(s, 6.84, 3.30, 5.65, 0.24, "BUKTI AWAL STUDI PENDAHULUAN (5 SESI, ~45 JAM)",
         size=8.6, color=CRIMSON, bold=True, spacing=80)
    clean_table(
        s, 6.84, 3.64, 5.64,
        [2.70, 1.44, 1.50],
        ["Kebijakan (Replay 13 Nov)", "Paparan E", "Perubahan F/jam"],
        [
            ("PCC statis 1:1:1", "6,62%", "0"),
            ("k-sampel-berturut", "6,24%", "55,0"),
            ("CUSUM simetris", "1,53%", "16,9"),
            ("CUSUM asimetris 4×", "0,18%", "1,6"),
        ],
        hdr_fill=OBSIDIAN, hdr_fg=WHITE, row_h=0.38, sz=9.0, hi_row=3, mono_cols={1, 2},
    )
    rect(s, 6.84, 5.64, 5.64, 1.04, fill=GOLD_PALE, line=GOLD_LIGHT, radius=0.06)
    text(s, 7.00, 5.74, 5.32, 0.22, "PELAJARAN PENTING (SESI 25 NOV · EPISODE SINGKAT ~4 DETIK)",
         size=8.0, color=GOLD, bold=True)
    text(s, 7.00, 5.98, 5.32, 0.62,
         "Asimetri tetap 8× hanya menurunkan paparan tipis (1,71% → 1,52%) sambil menahan 21% kapasitas sehat. "
         "Artinya, asimetri harus adaptif terhadap kondisi jaringan.",
         size=8.8, color=OBSIDIAN, ls=1.18)


# ---------------------------------------------------------------------------
# Slide 3 — Mengapa Pendekatan Saat Ini Belum Cukup (Subbab 1.2)
# ---------------------------------------------------------------------------
def slide_03_why_existing_fail(prs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    chrome(s, "02 · Tinjauan Pustaka",
           "Mengapa pendekatan yang ada belum menyelesaikan persoalan ini?",
           "Subbab 1.2 (Lampiran 1, Tabel 10): perbandingan empat kelompok pendekatan di literatur.", 3)

    approaches = [
        ("1. PCC Statis & ECMP", "Rasio tetap saat konfigurasi",
         "Jaga konsistensi sesi TCP dan ringan di router (Amalia et al., 2022; Arfianita et al., 2024).",
         "Buta degradasi real-time: koneksi baru tetap masuk ke jalur yang sedang rusak.",
         SLATE, MIST),
        ("2. Failover k-Sampel & SD-WAN", "Hitungan gagal berturut + hold-down",
         "Sudah memakai probe aktif dan pengatur waktu tunggu (Fu et al., 2024; Troia et al., 2025).",
         "Tidak menimbang kekuatan bukti sampel; nilai ambang heuristik dan simetris.",
         GOLD, GOLD_PALE),
        ("3. Skoring Sesaat & ML", "SAW / TOPSIS / prediksi ANN",
         "Skoring mudah dihitung; ML/ANN memodelkan multi-ISP (Ali et al., 2025).",
         "Tanpa memori memicu flapping; ML butuh data berlabel besar & prediksi cuaca LEO terbatas.",
         STEEL, STEEL_PALE),
        ("4. Deteksi Sekuensial & Histeresis", "CUSUM klasik & handover LEO",
         "CUSUM optimal (Lorden, 1971); ambang ganda redam osilasi (Tournaire et al., 2023).",
         "Ambang hanya dari batas alarm palsu, belum dari komitmen per-koneksi, headroom, atau SRLG.",
         CRIMSON, CRIMSON_PALE),
    ]
    coords = [(MX, 1.58), (6.79, 1.58), (MX, 4.08), (6.79, 4.08)]
    for (title, sub, pro, con, col, tint), (x, y) in zip(approaches, coords):
        rect(s, x, y, 5.92, 2.30, fill=WHITE, line=BORDER, radius=0.05)
        rect(s, x, y, 0.08, 2.30, fill=col)
        text(s, x + 0.24, y + 0.14, 5.45, 0.28, title, size=11.5, color=OBSIDIAN, bold=True)
        text(s, x + 0.24, y + 0.42, 5.45, 0.22, sub, size=8.6, color=col, bold=True)
        rect(s, x + 0.24, y + 0.72, 5.45, 0.62, fill=EMERALD_PALE, radius=0.05)
        text(s, x + 0.36, y + 0.78, 5.20, 0.50, "Kelebihan: " + pro, size=8.5, color=OBSIDIAN, ls=1.14)
        rect(s, x + 0.24, y + 1.44, 5.45, 0.72, fill=tint, radius=0.05)
        text(s, x + 0.36, y + 1.50, 5.20, 0.60, "Celah: " + con, size=8.5, color=OBSIDIAN, bold=True, ls=1.14)

    rect(s, MX, 6.54, 12.09, 0.42, fill=OBSIDIAN, radius=0.05)
    text(s, 0.80, 6.62, 11.7, 0.26,
         "Kesimpulan literatur: semua alat pembentuknya sudah matang secara terpisah, tetapi titik sambungnya belum dirumuskan.",
         size=9.2, color=GOLD_LIGHT, bold=True, align=PP_ALIGN.CENTER)


# ---------------------------------------------------------------------------
# Slide 4 — Peta Posisi Penelitian (Visual Kuadran 2x2)
# ---------------------------------------------------------------------------
def slide_04_position_map(prs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    chrome(s, "03 · Peta Posisi Penelitian",
           "Di mana posisi penelitian ini dibanding penelitian terdahulu?",
           "Pemetaan literatur pada dua sumbu: granularitas keputusan (situs → rasio hash per-koneksi) "
           "dan dasar penentuan ambang (heuristik → konsekuensi keputusan & headroom).", 4)

    picture_fit(s, os.path.join(IMG_NOV, "02_peta_posisi.png"),
                MX, 1.54, 8.15, 5.22,
                caption="Peta posisi paper terdekat terhadap wilayah usulan (belum ditemukan studi di kuadran kanan-atas pada 50 publikasi yang ditelaah)")

    # Right commentary cards
    rect(s, 9.00, 1.54, 3.71, 1.66, fill=WHITE, line=BORDER, radius=0.05)
    rect(s, 9.00, 1.54, 3.71, 0.06, fill=STEEL)
    text(s, 9.20, 1.70, 3.32, 0.24, "KUADRAN KIRI & BAWAH", size=8.4, color=STEEL, bold=True, spacing=80)
    text(s, 9.20, 1.98, 3.32, 1.10,
         "Penelitian PCC praktis, SD-WAN, SRLG, dan handover LEO sudah banyak, tetapi masih memakai ambang heuristik/tetap atau berhenti pada pemilihan rute/backup.",
         size=8.8, color=SLATE, ls=1.18)

    rect(s, 9.00, 3.36, 3.71, 1.76, fill=CRIMSON_PALE, line=CRIMSON_SOFT, radius=0.05)
    rect(s, 9.00, 3.36, 3.71, 0.06, fill=CRIMSON)
    text(s, 9.20, 3.52, 3.32, 0.24, "KUADRAN KANAN-ATAS (USULAN)", size=8.4, color=CRIMSON, bold=True, spacing=70)
    text(s, 9.20, 3.80, 3.32, 1.22,
         "Menyatukan keduanya: keputusan pada level rasio hash per-koneksi yang ambangnya diturunkan langsung dari konsekuensi komitmen koneksi dan headroom kapasitas.",
         size=8.9, color=OBSIDIAN, bold=True, ls=1.18)

    rect(s, 9.00, 5.28, 3.71, 1.54, fill=OBSIDIAN, radius=0.05)
    text(s, 9.20, 5.42, 3.32, 0.22, "CATATAN PENTING", size=8.2, color=GOLD_LIGHT, bold=True, spacing=90)
    text(s, 9.20, 5.68, 3.32, 1.02,
         "Gap integrasi yang terukur: bukan klaim menemukan CUSUM atau hashing baru, melainkan menghubungkannya lewat satu patokan operasional.",
         size=8.7, color=WHITE, ls=1.18)


# ---------------------------------------------------------------------------
# Slide 5 — LETAK KONTRIBUSI & BATAS KLAIM (Heart of the Seminar!)
# ---------------------------------------------------------------------------
def slide_05_contribution_location(prs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    chrome(s, "04 · Letak Kontribusi (Inti Tesis)",
           "Pemisahan tegas: apa yang diadopsi vs di mana letak kebaruannya",
           "Subbab 1.2.10 & 2.5.4: kontribusi dipasang tepat pada titik sambung, bukan pada komponen tunggal.", 5)

    # Top 3-stage visual architecture of novelty (from 05_LETAK_NOVELTY.md §5.6)
    # Stage 1: Adopted (NOT novelty)
    rect(s, MX, 1.56, 3.45, 2.38, fill=MIST, line=BORDER, radius=0.05)
    badge(s, 0.80, 1.70, 2.65, 0.28, "ADOPSI (BUKAN KLAIM NOVELTY)", fill=SLATE, fg=WHITE, size=7.6)
    bullets(s, 0.80, 2.08, 3.10, 1.74, [
        "CUSUM dua arah (alat deteksi)",
        "Histeresis ambang ganda",
        "Konsep SRLG (grup risiko)",
        "Consistent / quantized hashing",
        "Kontroler dua loop (desain pendukung)",
        "MikroTik PCC (aktuator uji)",
    ], size=8.6, color=SLATE, ls=1.18, sa=3)

    text(s, 4.12, 2.52, 0.34, 0.34, "→", size=20, color=CRIMSON, bold=True, align=PP_ALIGN.CENTER)

    # Stage 2: THE NOVELTY (Highlighted Hero Center!)
    rect(s, 4.50, 1.56, 4.78, 2.38, fill=CRIMSON_PALE, line=CRIMSON, radius=0.06, line_w=1.5)
    badge(s, 4.70, 1.70, 3.35, 0.28, "LETAK KONTRIBUSI UTAMA (TITIK SAMBUNG)", fill=CRIMSON, fg=WHITE, size=7.8)
    bullets(s, 4.70, 2.08, 4.40, 1.76, [
        "K1 · Model komitmen per-koneksi sebagai dasar konsekuensi keputusan.",
        "K2 (Terkuat) · Penurunan asimetri ambang dari konsekuensi + headroom (asimetri adaptif, bukan konstanta).",
        "K3 · Peta aksi sadar-SRLG + minimal-remap (evakuasi Starlink ke FO).",
    ], size=8.9, color=OBSIDIAN, ls=1.20, sa=5.0, bold=True)

    text(s, 9.32, 2.52, 0.34, 0.34, "→", size=20, color=EMERALD, bold=True, align=PP_ALIGN.CENTER)

    # Stage 3: Proof (K4)
    rect(s, 9.70, 1.56, 3.01, 2.38, fill=EMERALD_PALE, line=EMERALD, radius=0.05, line_w=1.0)
    badge(s, 9.88, 1.70, 2.45, 0.28, "BUKTI YANG DIUJI (K4)", fill=EMERALD, fg=WHITE, size=7.6)
    bullets(s, 9.88, 2.08, 2.68, 1.74, [
        "H1: E & F turun (U setara)",
        "H2: E turun & QoS membaik",
        "Ablasi: tetap vs adaptif",
        "Pembanding: PCC vs nftables",
        "Replay → shadow → aktif",
    ], size=8.6, color=OBSIDIAN, ls=1.20, sa=3.5)

    # Bottom clean 4-column table: Komponen | Sudah Ada | Yang Ditambahkan | Peran
    text(s, MX, 4.10, 9.0, 0.24, "MATRIKS PEMISAHAN KONTRIBUSI PER KOMPONEN",
         size=8.6, color=OBSIDIAN, bold=True, spacing=80)
    clean_table(
        s, MX, 4.38, 12.09,
        [2.20, 3.15, 4.74, 2.00],
        ["Komponen", "Sudah Ada di Literatur", "Penambahan pada Penelitian Ini", "Status Klaim"],
        [
            ("CUSUM Dua Arah", "Deteksi optimal berbasis ARL", "Memantau degradasi & pemulihan multi-WAN per-koneksi", "Alat (Adopsi)"),
            ("Ambang Asimetris", "Handover LEO bermargin tetap", "Diturunkan dari konsekuensi per-koneksi + headroom (dinamis)", "KONTRIBUSI INTI"),
            ("Peta Aksi SRLG", "Jalur disjoint primer/backup", "Diintegrasikan ke bobot hash: Starlink buruk → FO", "Kontribusi K3"),
            ("Kuantisasi Hash", "Consistent / quantized hashing", "Diikat ke status jalur dengan perpindahan bucket minimal", "Kontribusi K3"),
            ("Kontroler 2 Loop", "Offloading controller eksternal", "Loop cepat 6 s (ringan) + loop lambat 2 menit (headroom)", "Desain Pendukung"),
        ],
        hdr_fill=OBSIDIAN, hdr_fg=WHITE, row_h=0.41, sz=8.4, hi_row=1,
    )


# ---------------------------------------------------------------------------
# Slide 6 — Rumusan Masalah, Tujuan, & Batasan (1.3, 1.5, 1.7)
# ---------------------------------------------------------------------------
def slide_06_problem_objectives(prs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    chrome(s, "05 · Rumusan, Tujuan, & Batasan",
           "Pertanyaan penelitian, tiga tujuan khusus, dan ruang lingkup",
           "Subbab 1.3, 1.5, dan 1.7: diselaraskan penuh dengan naskah proposal terbaru (parameter packet loss & RTT).", 6)

    rect(s, MX, 1.56, 12.09, 1.52, fill=OBSIDIAN, radius=0.06)
    rect(s, MX, 1.56, 0.08, 1.52, fill=CRIMSON)
    text(s, 0.88, 1.66, 4.8, 0.22, "RUMUSAN MASALAH (SUBBAB 1.3)", size=8.4, color=GOLD_LIGHT, bold=True, spacing=120)
    text(s, 0.88, 1.92, 11.6, 0.62,
         "Bagaimana meningkatkan keandalan koneksi jaringan multi-WAN ketika terjadi degradasi "
         "kualitas jalur ISP berdasarkan parameter packet loss dan RTT?",
         size=12.2, color=WHITE, bold=True, ls=1.20)
    text(s, 0.88, 2.60, 11.6, 0.36,
         "Operasionalisasi (1.4–1.5): lapisan keputusan histeresis asimetris sekuensial dengan ambang adaptif "
         "pada 1 FO + 2 Starlink (menekan paparan E & frekuensi F, menjaga U, serta memperbaiki QoS klien).",
         size=8.8, color=BORDER, ls=1.14)

    objs = [
        ("T1 → K1–K2", "Model & Ambang Adaptif", CRIMSON, CRIMSON_PALE,
         "Merumuskan model pembagian beban per-koneksi dengan CUSUM dua arah (berbasis packet loss dan RTT) serta ambang evakuasi dan pemulihan adaptif berbasis headroom kapasitas."),
        ("T2 → K3", "Peta Aksi SRLG & Aktuator", EMERALD, EMERALD_PALE,
         "Merancang peta aksi sadar risiko bersama (SRLG) dan kuantisasi hash perubahan minimal, lalu mengimplementasikannya pada PCC RouterOS serta nftables Linux."),
        ("T3 → K4", "Evaluasi Komparatif", GOLD, GOLD_PALE,
         "Mengevaluasi kinerja sistem dibandingkan PCC statis, histeresis k-sampel-berturut, dan CUSUM simetris dari sisi E, U, F, dan QoS sisi klien."),
    ]
    ox = MX
    ow = 3.85
    og = 0.27
    for tag, title, col, tint, desc in objs:
        rect(s, ox, 3.28, ow, 2.74, fill=WHITE, line=BORDER, radius=0.05)
        rect(s, ox, 3.28, ow, 0.06, fill=col)
        badge(s, ox + 0.18, 3.48, 1.30, 0.26, tag, fill=col, size=8.0)
        text(s, ox + 0.18, 3.86, ow - 0.36, 0.30, title, size=11.0, color=OBSIDIAN, bold=True)
        text(s, ox + 0.18, 4.24, ow - 0.36, 1.62, desc, size=9.2, color=SLATE, ls=1.22)
        ox += ow + og

    rect(s, MX, 6.22, 12.09, 0.68, fill=MIST, line=BORDER, radius=0.05)
    rect(s, MX, 6.22, 0.07, 0.68, fill=SLATE)
    text(s, 0.84, 6.32, 1.60, 0.48, "BATASAN\n(SUBBAB 1.7)", size=8.0, color=OBSIDIAN, bold=True)
    text(s, 2.38, 6.30, 10.15, 0.54,
         "1 RT/RW Net (1 FO IndiHome + 2 Starlink, belum ke enterprise) · Observasi /ping M = 2 target (tanpa telemetri internal Starlink) · "
         "Aproksimasi orde-pertama Lorden (bukan MDP eksak) · PCC RouterOS & nftables (tanpa migrasi sesi aktif) · Keamanan API-SSL jaringan manajemen.",
         size=8.3, color=SLATE, ls=1.15)


# ---------------------------------------------------------------------------
# Slide 7 — Konsep Kerja Sistem & Arsitektur Dua Skala Waktu (Zero Formulas!)
# ---------------------------------------------------------------------------
def slide_07_system_concept(prs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    chrome(s, "06 · Konsep Kerja Sistem",
           "Arsitektur kontroler eksternal dengan pemisahan dua skala waktu",
           "Subbab 1.2.10, 2.5.1, & 2.5.6: router fokus meneruskan paket, otak keputusan berjalan terpisah via API-SSL.", 7)

    # Top architecture diagram (pure conceptual blocks)
    rect(s, MX, 1.56, 12.09, 2.56, fill=WHITE, line=BORDER, radius=0.05)
    text(s, 0.82, 1.66, 7.5, 0.22, "PEMISAHAN DATA PLANE ROUTER & KONTROLER EKSTERNAL (DESAIN PENDUKUNG)",
         size=8.2, color=CRIMSON, bold=True, spacing=80)

    wans = [("WAN1 · Fiber Optic", "Jalur independen", EMERALD, EMERALD_PALE, 2.00),
            ("WAN2 · Starlink A", "SRLG Grup 1 (LEO)", STEEL, STEEL_PALE, 2.66),
            ("WAN3 · Starlink B", "SRLG Grup 1 (LEO)", STEEL, STEEL_PALE, 3.32)]
    for wt, ws, wc, wbg, wy in wans:
        rect(s, 0.84, wy, 2.38, 0.56, fill=wbg, line=wc, radius=0.08, line_w=1.0)
        text(s, 0.96, wy + 0.06, 2.15, 0.22, wt, size=8.8, color=wc, bold=True)
        text(s, 0.96, wy + 0.28, 2.15, 0.20, ws, size=7.8, color=SLATE)

    text(s, 3.26, 2.74, 0.36, 0.34, "→", size=18, color=SLATE, bold=True, align=PP_ALIGN.CENTER)

    rect(s, 3.66, 2.02, 2.52, 1.84, fill=OBSIDIAN, radius=0.06)
    text(s, 3.82, 2.14, 2.22, 0.22, "AKTUATOR (DATA PLANE)", size=7.5, color=GOLD_LIGHT, bold=True, spacing=70)
    text(s, 3.82, 2.38, 2.22, 0.30, "MikroTik RB1100AHx4", size=10.6, color=WHITE, bold=True)
    bullets(s, 3.82, 2.76, 2.22, 1.02, [
        "Menjalankan /ping per WAN",
        "Mencatat stok koneksi aktif",
        "Membagi koneksi via PCC",
        "Pembanding: Linux nftables",
    ], size=8.0, color="D0D7DE", ls=1.18, sa=2, prefix="· ")

    badge(s, 6.32, 2.68, 1.32, 0.30, "API-SSL", fill=CRIMSON, fg=WHITE, size=8.2)
    text(s, 6.24, 3.00, 1.48, 0.42, "baca kondisi jalur\ntulis rasio baru", size=7.6, color=SLATE, align=PP_ALIGN.CENTER, ls=1.08)

    rect(s, 7.82, 1.98, 4.66, 1.92, fill=IVORY, line=CRIMSON, radius=0.06, line_w=1.1)
    text(s, 7.98, 2.06, 4.35, 0.22, "SERVER CONTROLLER (DUA SKALA WAKTU)", size=7.8, color=CRIMSON, bold=True, spacing=60)
    rect(s, 7.98, 2.34, 2.14, 1.42, fill=CRIMSON_PALE, line=CRIMSON_SOFT, radius=0.06)
    text(s, 8.08, 2.42, 1.94, 0.22, "Loop Cepat (tiap 6 detik)", size=8.4, color=CRIMSON, bold=True)
    bullets(s, 8.08, 2.68, 1.94, 1.00, [
        "Ringan (tambah & banding)",
        "Akumulasi bukti CUSUM",
        "Tentukan status jalur",
        "Remap hanya saat berubah",
    ], size=7.8, color=OBSIDIAN, ls=1.16, sa=2, prefix="· ")
    rect(s, 10.22, 2.34, 2.12, 1.42, fill=STEEL_PALE, line=BORDER, radius=0.06)
    text(s, 10.32, 2.42, 1.92, 0.22, "Loop Lambat (tiap 2 menit)", size=8.4, color=STEEL, bold=True)
    bullets(s, 10.32, 2.68, 1.92, 1.00, [
        "Ukur laju & umur koneksi",
        "Hitung headroom kapasitas",
        "Perbarui ambang adaptif",
        "Kalibrasi normal terpisah",
    ], size=7.8, color=OBSIDIAN, ls=1.16, sa=2, prefix="· ")

    # Bottom: 6 conceptual steps (plain Indonesian, zero formulas!)
    text(s, MX, 4.28, 9.0, 0.24, "ENAM LANGKAH ALUR KEPUTUSAN SECARA KONSEPTUAL",
         size=8.6, color=OBSIDIAN, bold=True, spacing=80)
    steps = [
        ("1", "Ukur Jalur", "Ping ke 2 target per WAN tiap 6 s; buruk jika hilang atau RTT naik >30 ms.", CRIMSON),
        ("2", "Timbang Bukti", "Dua target buruk serentak memberi bukti jauh lebih kuat daripada satu target.", CRIMSON),
        ("3", "Akumulasi", "CUSUM dua arah merangkum bukti lintas waktu agar transien 1 siklus tak memicu panik.", STEEL),
        ("4", "Uji Ambang", "Bandingkan bukti terhadap ambang evakuasi & pemulihan adaptif.", STEEL),
        ("5", "Peta SRLG", "Jika Starlink terganggu, alihkan bebannya ke FO (bukan Starlink lain).", EMERALD),
        ("6", "Ubah Minimal", "Bulatkan ke bucket hash dengan perpindahan seminimal mungkin.", EMERALD),
    ]
    sx = MX
    sw = 1.90
    sg = 0.138
    for num, st, sd, sc in steps:
        rect(s, sx, 4.58, sw, 1.90, fill=WHITE, line=BORDER, radius=0.05)
        rect(s, sx, 4.58, sw, 0.06, fill=sc)
        badge(s, sx + 0.14, 4.74, 0.36, 0.26, num, fill=sc, size=8.4)
        text(s, sx + 0.58, 4.75, sw - 0.70, 0.26, st, size=9.4, color=OBSIDIAN, bold=True)
        text(s, sx + 0.14, 5.10, sw - 0.28, 1.28, sd, size=8.2, color=SLATE, ls=1.16)
        sx += sw + sg

    rect(s, MX, 6.60, 12.09, 0.36, fill=EMERALD_PALE, radius=0.05)
    text(s, 0.80, 6.66, 11.7, 0.24,
         "Penyimpanan deret waktu JSONL (prasyarat uji) memungkinkan replay offline deterministik dan audit penuh setiap transisi.",
         size=8.5, color=EMERALD, bold=True, align=PP_ALIGN.CENTER)


# ---------------------------------------------------------------------------
# Slide 8 — KONSEP INTI: Mengapa Asimetris, Mengapa Adaptif, & Minimal-Remap
# (ZERO Formula Walls — Pure Conceptual Clarity!)
# ---------------------------------------------------------------------------
def slide_08_core_concept(prs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    chrome(s, "07 · Konsep Inti Usulan (K1–K3)",
           "Mengapa ambang harus asimetris, kapan ia berubah, dan bagaimana dieksekusi",
           "Subbab 2.5.4–2.5.5: inti kebaruan dijelaskan secara konseptual tanpa kerumitan aljabar.", 8)

    # Top Left: WHY ASYMMETRIC? (Komitmen Per-Koneksi)
    rect(s, MX, 1.56, 5.90, 2.74, fill=WHITE, line=BORDER, radius=0.05)
    rect(s, MX, 1.56, 5.90, 0.06, fill=CRIMSON)
    badge(s, 0.82, 1.72, 2.75, 0.26, "1 · MENGAPA HARUS ASIMETRIS?", fill=CRIMSON, fg=WHITE, size=8.0)
    text(s, 0.82, 2.06, 5.50, 0.26, "Konsekuensi dua jenis kesalahan tidak setara:", size=9.5, color=OBSIDIAN, bold=True)

    rect(s, 0.82, 2.38, 2.66, 1.32, fill=STEEL_PALE, radius=0.06)
    text(s, 0.94, 2.46, 2.42, 0.22, "Evakuasi (Cepat)", size=9.2, color=STEEL, bold=True)
    text(s, 0.94, 2.72, 2.42, 0.92,
         "Salah evakuasi hanya menahan kapasitas sesaat. Terlambat evakuasi mengirim koneksi baru ke jalur rusak.",
         size=8.6, color=SLATE, ls=1.18)

    rect(s, 3.64, 2.38, 2.66, 1.32, fill=CRIMSON_PALE, radius=0.06)
    text(s, 3.76, 2.46, 2.42, 0.22, "Pemulihan (Lebih Hati-hati)", size=9.2, color=CRIMSON, bold=True)
    text(s, 3.76, 2.72, 2.42, 0.92,
         "Pulih prematur MENAMBAT koneksi baru pada jalur yang masih buruk sepanjang umur koneksinya.",
         size=8.6, color=OBSIDIAN, bold=True, ls=1.18)

    text(s, 0.82, 3.82, 5.50, 0.36,
         "⇒ Komitmen per-koneksi menuntut syarat pemulihan lebih ketat daripada evakuasi.",
         size=8.7, color=CRIMSON_DARK, bold=True, ls=1.14)

    # Top Right: HOW MUCH ASYMMETRY? (Headroom Adaptation)
    rect(s, 6.80, 1.56, 5.91, 2.74, fill=WHITE, line=BORDER, radius=0.05)
    rect(s, 6.80, 1.56, 5.91, 0.06, fill=EMERALD)
    badge(s, 7.00, 1.72, 2.95, 0.26, "2 · SEBERAPA BESAR ASIMETRINYA?", fill=EMERALD, fg=WHITE, size=8.0)
    text(s, 7.00, 2.06, 5.50, 0.26, "Disesuaikan otomatis oleh kapasitas cadangan (headroom):", size=9.5, color=OBSIDIAN, bold=True)

    rect(s, 7.00, 2.38, 5.50, 0.60, fill=EMERALD_PALE, radius=0.06)
    text(s, 7.14, 2.44, 5.24, 0.48,
         "Kapasitas LONGGAR (jam normal): menahan kapasitas murah → asimetri BESAR agar pemulihan pasti.",
         size=8.6, color=OBSIDIAN, ls=1.16)

    rect(s, 7.00, 3.08, 5.50, 0.62, fill=GOLD_PALE, radius=0.06)
    text(s, 7.14, 3.14, 5.24, 0.50,
         "Kapasitas SEMPIT (jam sibuk): menahan kapasitas mahal → asimetri MENGECIL otomatis.",
         size=8.6, color=OBSIDIAN, bold=True, ls=1.16)

    text(s, 7.00, 3.82, 5.50, 0.36,
         "⇒ Satuan keputusan: koneksi-detik & kapasitas-detik (bukan uang); diperbarui tiap 2 menit.",
         size=8.6, color=EMERALD, bold=True, ls=1.14)

    # Bottom Full-Width: Visual SRLG + Minimal-Remap Demo (3 Buckets!)
    rect(s, MX, 4.48, 12.09, 2.40, fill=WHITE, line=BORDER, radius=0.05)
    rect(s, MX, 4.48, 0.08, 2.40, fill=STEEL)
    badge(s, 0.86, 4.62, 3.55, 0.26, "3 · EKSEKUSI: PETA AKSI SRLG + MINIMAL-REMAP", fill=STEEL, fg=WHITE, size=8.0)

    # Left half: Visual bucket switch
    text(s, 0.86, 4.98, 5.6, 0.22, "Contoh konkret N = 3 bucket PCC (nominal 1:1:1) saat Starlink A dievakuasi:",
         size=8.8, color=OBSIDIAN, bold=True)
    # Before boxes
    for i, (bl, bd, bc, bbg) in enumerate([("3/0", "FO", EMERALD, EMERALD_PALE),
                                           ("3/1", "SL-A", STEEL, STEEL_PALE),
                                           ("3/2", "SL-B", STEEL, STEEL_PALE)]):
        bx = 0.86 + i * 1.12
        rect(s, bx, 5.30, 1.02, 0.62, fill=bbg, line=bc, radius=0.08, line_w=1.0)
        text(s, bx, 5.34, 1.02, 0.22, bl, size=8.0, color=MUTED, bold=True, align=PP_ALIGN.CENTER, font=MONO)
        text(s, bx, 5.56, 1.02, 0.26, bd, size=9.6, color=bc, bold=True, align=PP_ALIGN.CENTER, font=MONO)

    text(s, 4.26, 5.44, 0.56, 0.34, "⇒", size=20, color=CRIMSON, bold=True, align=PP_ALIGN.CENTER)

    # After boxes
    for i, (bl, bd, bc, bbg, chg) in enumerate([("3/0", "FO (tetap)", EMERALD, EMERALD_PALE, False),
                                                ("3/1", "FO (PINDAH)", CRIMSON, CRIMSON_PALE, True),
                                                ("3/2", "SL-B (tetap)", STEEL, STEEL_PALE, False)]):
        bx = 4.86 + i * 1.24
        rect(s, bx, 5.30, 1.14, 0.62, fill=bbg, line=bc, radius=0.08, line_w=(1.6 if chg else 1.0))
        text(s, bx, 5.34, 1.14, 0.22, bl, size=8.0, color=(CRIMSON if chg else MUTED), bold=True, align=PP_ALIGN.CENTER, font=MONO)
        text(s, bx, 5.56, 1.14, 0.26, bd, size=8.0, color=bc, bold=True, align=PP_ALIGN.CENTER, font=MONO)

    text(s, 0.86, 6.04, 7.65, 0.68,
         "Hanya 1 bucket (3/1) dipindah ke FO (bukan ke Starlink B karena berbagi SRLG). "
         "Bucket 3/0 & 3/2 tidak berubah, dan koneksi aktif tetap berjalan utuh.",
         size=8.8, color=SLATE, ls=1.18)

    # Right mini box: 3 SRLG rules summary
    rect(s, 8.76, 4.66, 3.74, 2.04, fill=OBSIDIAN, radius=0.06)
    text(s, 8.94, 4.78, 3.40, 0.22, "ATURAN RINGKAS PETA AKSI", size=8.2, color=GOLD_LIGHT, bold=True, spacing=80)
    bullets(s, 8.94, 5.06, 3.40, 1.54, [
        "Starlink buruk → alihkan ke FO (hindari SRLG).",
        "FO buruk → bagi merata ke Starlink sehat.",
        "Semua buruk → pertahankan rasio nominal.",
        "Aktuator uji: PCC RouterOS & pembanding Linux nftables.",
    ], size=8.3, color=WHITE, ls=1.18, sa=4, prefix="▪ ")


# ---------------------------------------------------------------------------
# Slide 9 — Bukti Pengamatan Nyata 106 Jam: Starlink A (Gambar 4)
# ---------------------------------------------------------------------------
def slide_09_starlink_a_106h(prs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    chrome(s, "08 · Bukti Data Nyata (106 Jam)",
           "Histeresis asimetris menekan perubahan status Starlink A hingga 84,5%",
           "Rekaman lapangan 13 November s.d. 3 Desember 2026 (105,8 jam efektif, 19 sesi): "
           "asimetri menahan pemulihan semu saat gangguan beruntun.", 9)

    picture_fit(s, os.path.join(IMG_G, "gambar4_perbandingan_histeresis.png"),
                MX, 1.54, 8.20, 5.14,
                caption="Gambar 4 · Starlink A (ether1-ISP-A) · 13 Nov s.d. 3 Des 2026 (105,8 jam efektif)")

    rect(s, 9.04, 1.54, 3.67, 3.52, fill=WHITE, line=BORDER, radius=0.05)
    rect(s, 9.04, 1.54, 3.67, 0.06, fill=CRIMSON)
    text(s, 9.24, 1.70, 3.30, 0.24, "PERUBAHAN STATUS DALAM 105,8 JAM", size=8.1, color=CRIMSON, bold=True, spacing=60)

    bars = [
        ("k-berturut (k = 3)", "387  (3,66 / jam)", CRIMSON, 1.00),
        ("CUSUM simetris (h = 12)", "79   (0,75 / jam · −79,6%)", GOLD, 79 / 387.0),
        ("CUSUM asimetris (12 / 48)", "60   (0,57 / jam · −84,5%)", EMERALD, 60 / 387.0),
    ]
    by = 2.10
    for blbl, vtxt, bcol, frac in bars:
        text(s, 9.24, by, 3.25, 0.22, blbl, size=8.8, color=OBSIDIAN, bold=True)
        rect(s, 9.24, by + 0.26, 3.25, 0.26, fill=MIST, radius=0.15)
        rect(s, 9.24, by + 0.26, max(0.32, 3.25 * frac), 0.26, fill=bcol, radius=0.15)
        text(s, 9.24, by + 0.56, 3.25, 0.22, vtxt, size=8.4, color=bcol, bold=True, font=MONO)
        by += 0.94

    rect(s, 9.04, 5.22, 3.67, 1.66, fill=OBSIDIAN, radius=0.05)
    text(s, 9.24, 5.36, 3.30, 0.22, "ARTI PRAKTIS DI LAPANGAN", size=8.2, color=GOLD_LIGHT, bold=True, spacing=80)
    text(s, 9.24, 5.64, 3.30, 1.14,
         "Aturan hitungan tetap berulang kali bolak-balik saat gangguan beruntun. "
         "CUSUM asimetris memotong osilasi secara tajam sambil menjaga alarm palsu rendah (0,34/jam pada kondisi bersih).",
         size=8.6, color=WHITE, ls=1.18)


# ---------------------------------------------------------------------------
# Slide 10 — Bukti Pemantauan Serentak 3 Jalur: FO & Starlink B (Lampiran 2)
# ---------------------------------------------------------------------------
def slide_10_three_links(prs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    chrome(s, "09 · Pemantauan Tiga Jalur (Lampiran 2)",
           "896.721 probe lintas 3 WAN: bukti visual SRLG & degradasi FO",
           "Pemantauan serentak (13 Nov – 3 Des 2026): Starlink A & B jatuh bersama, "
           "sedangkan FO jauh lebih bersih namun memiliki gangguan independen.", 10)

    picture_fit(s, os.path.join(IMG_G, "gambar4_fo_perbandingan_histeresis.png"),
                MX, 1.54, 5.88, 3.52,
                caption="Gambar 12 · Fiber Optic (FO) · 106,0 jam · alarm palsu bersih 0,00/jam")
    picture_fit(s, os.path.join(IMG_G, "gambar4_starlink_b_perbandingan_histeresis.png"),
                6.82, 1.54, 5.88, 3.52,
                caption="Gambar 13 · Starlink B · 106,0 jam · pita gangguan sejajar dengan Starlink A (SRLG)")

    clean_table(
        s, MX, 5.40, 12.09,
        [2.02, 1.25, 1.45, 2.15, 2.25, 2.97],
        ["Jalur WAN (19 Sesi)", "Durasi", "Alarm Palsu", "k-berturut (k=3)", "CUSUM sim. (h=12)", "CUSUM asim. (12/48) · Rasio Bawaan"],
        [
            ("Fiber Optic (FO)", "106,0 jam", "0,00 / jam", "45 (0,42/jam)", "37 (0,35/jam)", "36 (0,34/jam) · tunda pulih 6,6×"),
            ("Starlink A", "105,8 jam", "0,34 / jam", "387 (3,66/jam)", "79 (0,75/jam)", "60 (0,57/jam) · tunda pulih 2,7×"),
            ("Starlink B", "106,0 jam", "0,33 / jam", "320 (3,02/jam)", "60 (0,57/jam)", "50 (0,47/jam) · tunda pulih 2,8×"),
        ],
        hdr_fill=OBSIDIAN, hdr_fg=WHITE, row_h=0.37, sz=8.4, mono_cols={1, 2, 3, 4},
    )


# ---------------------------------------------------------------------------
# Slide 11 — Hipotesis, Pengujian Aman Berjenjang, & Jadwal NDLC
# ---------------------------------------------------------------------------
def slide_11_evaluation_ndlc(prs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    chrome(s, "10 · Pengujian & Metodologi NDLC",
           "Rencana pembuktian hipotesis, ablasi, dan jadwal 3 bulan",
           "Subbab 1.4 & Bab II (Tabel 1, 8, 9): pengujian bertahap yang aman bagi pelanggan "
           "sekaligus menguji kebaruan (H1) dan manfaat klien (H2).", 11)

    # Top: H1 & H2 + Ablation callout
    rect(s, MX, 1.56, 5.90, 1.72, fill=WHITE, line=BORDER, radius=0.05)
    rect(s, MX, 1.56, 0.08, 1.72, fill=CRIMSON)
    badge(s, 0.84, 1.70, 2.50, 0.25, "H1 · MENGUJI KEBARUAN (TESIS)", fill=CRIMSON, fg=WHITE, size=7.8)
    text(s, 0.84, 2.02, 5.50, 0.72,
         "Ambang adaptif berbasis kondisi operasional menurunkan paparan koneksi pada jalur terdegradasi (E) "
         "dan frekuensi rekonfigurasi (F) dibanding k-sampel (B) & CUSUM simetris (C) pada U yang setara.",
         size=8.8, color=OBSIDIAN, ls=1.15)
    text(s, 0.84, 2.84, 5.50, 0.34,
         "Dilengkapi analisis sensitivitas rasio tetap (×2, ×4, ×8) untuk memisahkan efek asimetris vs adaptif.",
         size=8.1, color=CRIMSON, bold=True, ls=1.12)

    rect(s, 6.80, 1.56, 5.91, 1.72, fill=WHITE, line=BORDER, radius=0.05)
    rect(s, 6.80, 1.56, 0.08, 1.72, fill=STEEL)
    badge(s, 7.02, 1.70, 2.65, 0.25, "H2 · MENGUJI MANFAAT KLIEN", fill=STEEL, fg=WHITE, size=7.8)
    text(s, 7.02, 2.02, 5.50, 0.72,
         "Sistem yang diusulkan (D) menurunkan paparan E serta memperbaiki QoS sisi klien (delay, jitter, "
         "packet loss turun; throughput naik) dibanding PCC statis 1:1:1 (A) saat terjadi degradasi jalur.",
         size=8.8, color=OBSIDIAN, ls=1.15)
    text(s, 7.02, 2.84, 5.50, 0.34,
         "Uji statistik: Shapiro–Wilk → uji-t/Wilcoxon (berpasangan) & Mann–Whitney U (produksi), α = 0,05 + CI 95%.",
         size=8.1, color=STEEL, bold=True, ls=1.12)

    # Middle: 3 Safe Validation Stages + Controlled Tests
    rect(s, MX, 3.44, 5.90, 3.44, fill=WHITE, line=BORDER, radius=0.05)
    rect(s, MX, 3.44, 5.90, 0.06, fill=EMERALD)
    text(s, 0.84, 3.60, 5.45, 0.24, "VALIDASI BERTAHAP & AMAN BAGI PELANGGAN", size=8.5, color=EMERALD, bold=True, spacing=70)
    stages = [
        ("Tahap 1 · Replay Offline", "Semua skenario (A–E) dijalankan pada rekaman identik → selisih murni dari aturan keputusan.", EMERALD),
        ("Tahap 2 · Mode Bayangan + Uji Terkendali", "Berjalan serentak read-only tanpa mengubah router; injeksi tc/netem di jam sepi pada PCC & Linux nftables.", STEEL),
        ("Tahap 3 · Produksi Aktif Berjenjang", "Pergantian A vs D pada blok waktu berimbang (jam sibuk/normal), saklar rollback seketika, + stratifikasi cuaca & headroom.", CRIMSON),
    ]
    sy = 3.92
    for stt, sdd, scc in stages:
        rect(s, 0.84, sy, 5.46, 0.86, fill=MIST, radius=0.06)
        rect(s, 0.84, sy, 0.06, 0.86, fill=scc)
        text(s, 1.00, sy + 0.08, 5.20, 0.22, stt, size=8.9, color=scc, bold=True)
        text(s, 1.00, sy + 0.32, 5.20, 0.48, sdd, size=8.2, color=SLATE, ls=1.14)
        sy += 0.96

    # Bottom right: 3-Month NDLC Gantt (Tabel 1)
    rect(s, 6.80, 3.44, 5.91, 3.44, fill=WHITE, line=BORDER, radius=0.05)
    rect(s, 6.80, 3.44, 5.91, 0.06, fill=GOLD)
    text(s, 7.02, 3.60, 5.45, 0.24, "JADWAL PENELITIAN 3 BULAN · NDLC (TABEL 1)", size=8.5, color=GOLD, bold=True, spacing=70)
    rect(s, 7.02, 3.92, 5.46, 0.30, fill=OBSIDIAN)
    text(s, 7.12, 3.97, 2.95, 0.20, "Tahapan NDLC", size=7.8, color=WHITE, bold=True)
    for ml, mx in (("Bln 1", 10.16), ("Bln 2", 10.92), ("Bln 3", 11.68)):
        text(s, mx, 3.97, 0.72, 0.20, ml, size=7.8, color=WHITE, bold=True, align=PP_ALIGN.CENTER)

    sched = [
        ("1. Analysis & Baseline", (1, 0, 0), CRIMSON),
        ("2. Design Model & Ambang", (1, 0, 0), CRIMSON),
        ("3. Simulation Prototyping", (1, 1, 0), STEEL),
        ("4. Implementation Bertahap", (0, 1, 0), STEEL),
        ("5. Monitoring (E, U, F, QoS)", (0, 1, 1), EMERALD),
        ("6. Management & Tesis", (0, 0, 1), GOLD),
    ]
    gy = 4.26
    for idx_r, (slbl, bars, bcol) in enumerate(sched):
        rect(s, 7.02, gy, 5.46, 0.40, fill=(WHITE if idx_r % 2 == 0 else MIST), line=BORDER, line_w=0.5)
        text(s, 7.12, gy + 0.09, 2.95, 0.22, slbl, size=8.3, color=OBSIDIAN, bold=True)
        for bi, on in enumerate(bars):
            bx = 10.20 + bi * 0.76
            if on:
                rect(s, bx, gy + 0.08, 0.62, 0.24, fill=bcol, radius=0.30)
                text(s, bx, gy + 0.09, 0.62, 0.20, "✓", size=8.4, color=WHITE, bold=True, align=PP_ALIGN.CENTER)
            else:
                rect(s, bx, gy + 0.08, 0.62, 0.24, fill=IVORY, line=BORDER, radius=0.30)
        gy += 0.41


# ---------------------------------------------------------------------------
# Slide 12 — Penutup & Kalimat Klaim Utama
# ---------------------------------------------------------------------------
def slide_12_closing(prs, close_path):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    s.shapes.add_picture(close_path, 0, 0, width=Inches(SW), height=Inches(SH))
    rect(s, 0, 0, 0.16, SH, fill=GOLD)

    text(s, 0.86, 0.68, 6.0, 0.24, "RINGKASAN & PENUTUP", size=9.2, color=GOLD_LIGHT, bold=True, spacing=160)
    text(s, 0.86, 1.00, 9.8, 0.56, "Ringkasan konsep, letak kontribusi, & rencana bukti",
         size=25.5, color=WHITE, bold=True)
    rect(s, 0.86, 1.62, 1.50, 0.045, fill=GOLD)

    # Defensible claim callout (05_LETAK_NOVELTY.md §5.4)
    rect(s, 0.86, 1.86, 10.20, 1.06, fill="2A1A1D", line=GOLD, radius=0.06, line_w=1.0)
    text(s, 1.06, 1.96, 9.80, 0.22, "KALIMAT KLAIM UTAMA PENELITIAN", size=8.0, color=GOLD_LIGHT, bold=True, spacing=100)
    text(s, 1.06, 2.22, 9.80, 0.62,
         "«Penelitian ini menurunkan besar asimetri ambang histeresis dari konsekuensi keputusan per-koneksi dan headroom kapasitas, "
         "lalu menerjemahkannya ke rasio hash sadar-SRLG dengan perubahan pemetaan minimal (bukan mengklaim CUSUM atau PCC sebagai temuan baru).»",
         size=9.8, color=WHITE, italic=True, ls=1.18)

    items = [
        ("01 · KONSEP", "Komitmen per-koneksi menjelaskan MENGAPA ambang harus asimetris; headroom menjelaskan SEBERAPA asimetris pada saat itu."),
        ("02 · BUKTI AWAL", "Pengamatan 106 jam (896.721 probe) pada FO, Starlink A, & B membuktikan SRLG dan reduksi perubahan status hingga 84,5%."),
        ("03 · KEJUJURAN BATAS", "Satu situs RT/RW Net (belum generalisasi enterprise), tanpa migrasi sesi aktif, serta validasi ablasi & nftables pada tahap pengujian."),
    ]
    ty = 3.16
    for tag, desc in items:
        badge(s, 0.86, ty, 2.05, 0.30, tag, fill=CRIMSON, fg=GOLD_LIGHT, size=8.2)
        text(s, 3.08, ty + 0.01, 8.90, 0.52, desc, size=10.2, color="E6EDF3", ls=1.16)
        ty += 0.72

    rect(s, 0.86, 5.44, 11.6, 0.015, fill="4A3B3D")
    text(s, 0.86, 5.64, 7.8, 0.44, "Terima Kasih · Mohon Masukan & Arahan", size=22, color=WHITE, bold=True)
    text(s, 0.86, 6.16, 8.4, 0.58,
         "Kasmil Papalia (D082252011) · Pembimbing I: Dr. Eng. Ady Wahyudi Paundu, S.T., M.T.\n"
         "Program Studi Magister Teknik Informatika · Fakultas Teknik · Universitas Hasanuddin",
         size=9.4, color="C9B8BA", ls=1.22)

    logo_p = os.path.join(ASSETS, "logo_unhas.png")
    rect(s, 11.42, 0.70, 1.12, 1.30, fill=WHITE, radius=0.10)
    s.shapes.add_picture(logo_p, Inches(11.54), Inches(0.80), height=Inches(1.10))
    badge(s, 9.64, 5.88, 2.86, 0.38, "Sesi Diskusi & Tanya Jawab", fill=CRIMSON, fg=WHITE, size=9.2)


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------
def main():
    panel_path, close_path = ensure_cover_assets()
    prs = Presentation()
    prs.slide_width = Inches(SW)
    prs.slide_height = Inches(SH)

    slide_01_cover(prs, panel_path)
    slide_02_problem_reality(prs)
    slide_03_why_existing_fail(prs)
    slide_04_position_map(prs)
    slide_05_contribution_location(prs)
    slide_06_problem_objectives(prs)
    slide_07_system_concept(prs)
    slide_08_core_concept(prs)
    slide_09_starlink_a_106h(prs)
    slide_10_three_links(prs)
    slide_11_evaluation_ndlc(prs)
    slide_12_closing(prs, close_path)

    notes = [
        "Slide 1: Mulai langsung dengan 1 kalimat tesis (aturan A1/A4 di 06_SEMINAR_TANYA_JAWAB.md): bukan sekadar deteksi degradasi, tetapi menurunkan besar asimetri ambang dari konsekuensi komitmen per-koneksi dan headroom.",
        "Slide 2: Bukti nyata di RT/RW Net Desa Waeura (1 FO + 2 Starlink): puncak beban 174 Mbps > FO 82 Mbps, korelasi SRLG 0,57-0,78, FO 57% siklus buruk di 17-18 Nov, serta replay 5 sesi awal (6,62% -> 0,18%) dan dilema asimetri 8x di 25 Nov (menahan 21% kapasitas sehat).",
        "Slide 3: Mengapa pendekatan eksisting belum cukup: PCC statis buta degradasi, failover k-sampel/SD-WAN heuristik, skoring sesaat flapping & ML berat, sedangkan CUSUM/histeresis klasik belum dikaitkan dengan komitmen per-koneksi dan headroom.",
        "Slide 4: Tunjukkan langsung kuadran kanan-atas pada peta posisi (02_peta_posisi.png) yang belum terisi pada 50 publikasi (2023–2026) yang ditelaah. Tekankan ini celah integrasi terukur berdasarkan penelusuran literatur.",
        "Slide 5 (KUNCI): Bedakan tegas apa yang ADOPSI (CUSUM, histeresis, SRLG, hashing, dua loop, PCC) dan apa LETAK KONTRIBUSI UTAMA (titik sambung: komitmen per-koneksi + headroom -> ambang adaptif -> peta aksi SRLG minimal-remap). Siap jawab jika ditanya 'ini kan cuma integrasi?': betul, titik sambungnya dapat diturunkan, diukur (E/U/F), dan direplikasi.",
        "Slide 6: Rumusan masalah ringkas berbasis packet loss & RTT (1.3), 3 tujuan khusus T1-T3 yang memetakan langsung ke K1-K4 (1.5), serta 7 batasan ruang lingkup (1.7).",
        "Slide 7: Jelaskan alur 6 langkah secara konseptual dan pemisahan Loop Cepat (6 s) vs Loop Lambat (2 menit) sebagai desain pendukung agar router ringan. Catatan jebakan penguji: q0 TIDAK diperbarui di loop lambat, hanya lewat kalibrasi berlabel (2.5.6).",
        "Slide 8 (KONSEP INTI TANPA DINDING RUMUS): Dua pertanyaan kunci — Komitmen per-koneksi menjawab MENGAPA ambang harus asimetris (pemulihan prematur menambat koneksi sepanjang umurnya); Headroom menjawab SEBERAPA besar asimetri saat itu (mengecil saat kapasitas sempit). Tunjukkan contoh visual 3 bucket PCC (hanya 3/1 pindah ke FO, bukan ke Starlink B). Detail rumus tertutup ada di naskah Subbab 2.5.4-2.5.5 jika penguji menanyakan.",
        "Slide 9: Bukti nyata 105,8 jam pada Starlink A (Gambar 4, 13 Nov - 3 Des 2026): k=3 berganti 387 kali, CUSUM simetris 79 kali, CUSUM asimetris hanya 60 kali (-84,5%) dengan alarm palsu bersih 0,34/jam.",
        "Slide 10: Bukti pemantauan serentak 896.721 probe pada FO & Starlink B (Lampiran 2: Gambar 12, Gambar 13, Tabel 11). Tunjukkan pita degradasi Starlink A & B yang sejajar (bukti visual SRLG) vs FO yang jauh lebih bersih (FA 0,00/jam) namun punya gangguan independen. Rasio asimetri informasi bawaan dari Tabel 6: 2,7-6,6x.",
        "Slide 11: H1 adalah inti tesis (menguji kebaruan: E & F lebih rendah pada U setara + analisis sensitivitas/ablasi rasio tetap x2/x4/x8), H2 menguji manfaat ke klien vs PCC statis. Validasi bertahap aman: replay -> mode bayangan (PCC & nftables) -> produksi aktif dengan rollback, jadwal NDLC 3 bulan.",
        "Slide 12: Tutup dengan 1 kalimat klaim defensible, ringkasan konsep-bukti-batas secara jujur (1 situs, tanpa migrasi sesi, ablasi di tahap pengujian), lalu buka diskusi.",
    ]
    for sl, nt in zip(prs.slides, notes):
        sl.notes_slide.notes_text_frame.text = nt

    prs.save(OUT)
    print(f"SUCCESS -> {OUT} ({len(prs.slides)} slides)")


if __name__ == "__main__":
    main()
