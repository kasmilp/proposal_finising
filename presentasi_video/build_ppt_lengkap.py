# -*- coding: utf-8 -*-
"""Generator PPT Lengkap (18 Slide) untuk Video Presentasi Tesis S2.

Memperluas dek Seminar Proposal 12 slide (`presentasi_ppt/build_ppt_konsep.py`)
menjadi 18 slide komprehensif (~15-18 menit video) dengan gaya editorial
Unhas Crimson yang seragam, mencakup:
  - Slide 01-07: Sampul, Masalah Lapangan, Tinjauan Pustaka, Peta Posisi,
                 Letak Kontribusi, Rumusan/Tujuan/Batasan, Konsep 2 Loop
  - Slide 08: [Baru] Detail Arsitektur 5 Lapisan & 10 Invarian Keamanan
  - Slide 09: [Baru] Skema Data, Kolektor Baseline, & Replay Deterministik
  - Slide 10: [Baru] Mekanisme CUSUM Dua Arah, LLR Biner, & Asimetri Bawaan
  - Slide 11: Konsep Inti (Komitmen Per-Koneksi, Headroom, Peta Aksi SRLG)
  - Slide 12: [Baru] Formulasi Ambang Adaptif & Metrik Frontier (E, U, F)
  - Slide 13: Bukti Pengamatan Nyata 106 Jam — Starlink A (Gambar 4)
  - Slide 14: Bukti Pemantauan Serentak 3 Jalur — FO & Starlink B (896.721 Probe)
  - Slide 15: [Baru] Sintesis 7 Temuan Pra-Penelitian & Kesiapan Desain
  - Slide 16: Hipotesis H1-H2, Validasi Bertahap Aman, & Jadwal NDLC 3 Bulan
  - Slide 17: [Baru] Antisipasi Pertanyaan Kunci Penguji & Garis Pertahanan Klaim
  - Slide 18: Penutup & Kalimat Klaim Utama

Run:  .\.venv\Scripts\python.exe presentasi_video/build_ppt_lengkap.py
Out:  presentasi_video/Presentasi_Lengkap_Video_2026.pptx
"""
import os

from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

BASE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(BASE)
ASSETS = os.path.join(ROOT, "presentasi_ppt", "assets_sempro")
IMG_G = os.path.join(ROOT, "G")
IMG_NOV = os.path.join(ROOT, "pemetaan_novelty", "diagram")
IMG_ARS = os.path.join(ROOT, "pemetaan_arsitektur", "diagram")
OUT = os.path.join(BASE, "Presentasi_Lengkap_Video_2026.pptx")

# Palette: Unhas Crimson Editorial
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
TOTAL = 18


def rgb(hx):
    return RGBColor.from_string(hx)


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

    text(slide, MX, 0.20, 7.2, 0.22, section.upper(), size=8.4, color=CRIMSON, bold=True, spacing=130)
    text(slide, MX, 0.42, 11.4, 0.46, title, size=21.0, color=OBSIDIAN, bold=True, ls=1.02)
    text(slide, MX, 0.90, 11.4, 0.36, subtitle, size=9.6, color=SLATE, ls=1.10)

    text(slide, SW - MX - 1.1, 0.20, 1.1, 0.26, f"{num:02d} / {TOTAL:02d}",
         size=9.2, color=MUTED, bold=True, font=MONO, align=PP_ALIGN.RIGHT)
    rect(slide, MX, 1.34, SW - 2 * MX, 0.015, fill=BORDER)

    # Subtle top-right footer marker (keeps bottom margin extra clean for video subtitles)
    rect(slide, MX, 7.12, SW - 2 * MX, 0.012, fill=BORDER)
    text(slide, MX, 7.17, 9.6, 0.22,
         "Presentasi Lengkap Proposal Tesis S2 · Kasmil Papalia (D082252011) · Universitas Hasanuddin",
         size=7.5, color=MUTED)
    text(slide, SW - MX - 2.6, 7.17, 2.6, 0.22, "Edisi Video Komprehensif",
         size=7.5, color=CRIMSON, bold=True, align=PP_ALIGN.RIGHT)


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
# Slide 01 — Sampul
# ---------------------------------------------------------------------------
def slide_01_cover(prs, panel_path):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    set_bg(s, IVORY)

    panel_x = 8.82
    s.shapes.add_picture(panel_path, Inches(panel_x), 0, width=Inches(SW - panel_x), height=Inches(SH))
    rect(s, panel_x - 0.04, 0, 0.04, SH, fill=GOLD)
    rect(s, 0, 0, 0.16, SH, fill=CRIMSON)

    badge(s, 0.78, 0.72, 3.65, 0.32, "PRESENTASI LENGKAP PROPOSAL TESIS S2", fill=CRIMSON_PALE, fg=CRIMSON, size=8.3)
    text(s, 0.78, 1.18, 7.65, 2.25,
         "Pengembangan Histeresis\nAsimetris Sekuensial untuk\nPenyesuaian Rasio Dinamis\nMulti-WAN FO & Satelit LEO",
         size=28.0, color=OBSIDIAN, bold=True, ls=1.02)

    rect(s, 0.78, 3.58, 1.45, 0.05, fill=CRIMSON)
    rect(s, 0.78, 3.76, 7.55, 1.06, fill=WHITE, line=BORDER, radius=0.05)
    rect(s, 0.78, 3.76, 0.06, 1.06, fill=CRIMSON)
    text(s, 0.98, 3.86, 7.20, 0.86,
         "Inti gagasan: menurunkan besar asimetri ambang evakuasi dan pemulihan dari konsekuensi "
         "komitmen per-koneksi serta headroom kapasitas, lalu menerjemahkannya ke rasio hash "
         "sadar risiko bersama dengan perubahan pemetaan minimal (studi kasus PCC MikroTik).",
         size=10.0, color=SLATE, ls=1.20)

    rect(s, 0.78, 5.06, 7.55, 0.015, fill=BORDER)
    text(s, 0.78, 5.22, 3.65, 0.22, "PENYUSUN", size=7.8, color=CRIMSON, bold=True, spacing=120)
    text(s, 0.78, 5.46, 3.65, 0.28, "Kasmil Papalia", size=13.0, color=OBSIDIAN, bold=True)
    text(s, 0.78, 5.76, 3.65, 0.24, "NIM D082252011", size=9.6, color=SLATE, font=MONO)

    text(s, 4.55, 5.22, 3.85, 0.22, "PEMBIMBING I", size=7.8, color=CRIMSON, bold=True, spacing=120)
    text(s, 4.55, 5.46, 3.85, 0.30, "Dr. Eng. Ady Wahyudi Paundu, S.T., M.T.", size=11.2, color=OBSIDIAN, bold=True)
    text(s, 4.55, 5.76, 3.85, 0.24, "Departemen Teknik Informatika · Unhas", size=9.2, color=SLATE)

    text(s, 0.78, 6.26, 7.60, 0.34,
         "Program Studi Magister Teknik Informatika · Fakultas Teknik · Universitas Hasanuddin · Gowa, 2026",
         size=8.6, color=MUTED)

    logo_p = os.path.join(ASSETS, "logo_unhas.png")
    rect(s, 10.34, 0.74, 1.48, 1.72, fill=WHITE, radius=0.10)
    s.shapes.add_picture(logo_p, Inches(10.50), Inches(0.86), height=Inches(1.48))

    text(s, 9.24, 2.74, 3.68, 0.24, "CAKUPAN PEMBAHASAN", size=8.4, color=GOLD_LIGHT, bold=True, spacing=140)
    rect(s, 9.24, 3.04, 3.60, 0.015, fill="4A3B3D")
    agenda = [
        ("01", "Masalah Lapangan & Tinjauan Pustaka"),
        ("02", "Peta Posisi, Letak Novelty, & Tujuan"),
        ("03", "Arsitektur 2 Loop, 5 Lapisan, & Skema Data"),
        ("04", "CUSUM Dua Arah, Ambang Adaptif, & SRLG"),
        ("05", "Bukti 106 Jam (896.721 Probe) & 7 Temuan"),
        ("06", "Pengujian NDLC & Antisipasi Tanya Jawab"),
    ]
    yy = 3.22
    for num, lbl in agenda:
        text(s, 9.24, yy, 0.44, 0.28, num, size=9.2, color=GOLD_LIGHT, bold=True, font=MONO)
        text(s, 9.72, yy, 3.25, 0.28, lbl, size=9.2, color=WHITE)
        yy += 0.44

    badge(s, 9.24, 6.08, 3.55, 0.36, "Konsep · Arsitektur · Bukti · Pertahanan", fill=CRIMSON, fg=WHITE, size=8.4)


# ---------------------------------------------------------------------------
# Slide 02 — Masalah Nyata di Lapangan (Bab 1.1)
# ---------------------------------------------------------------------------
def slide_02_problem_reality(prs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    chrome(s, "01 · Masalah Nyata di Lapangan",
           "Rasio PCC statis gagal pada jaringan multi-WAN heterogen FO–LEO",
           "Pengamatan di RT/RW Net Desa Waeura (1 FO + 2 Starlink): masalah inti bukan sekadar "
           "deteksi gangguan, melainkan mengatur kehati-hatian keputusan.", 2)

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
        rect(s, kx, 1.50, 3.88, 1.34, fill=WHITE, line=BORDER, radius=0.05)
        rect(s, kx, 1.50, 3.88, 0.06, fill=col)
        text(s, kx + 0.18, 1.64, 3.52, 0.38, big, size=18.5, color=col, bold=True, font=MONO)
        text(s, kx + 0.18, 2.08, 3.52, 0.24, ttl, size=9.2, color=OBSIDIAN, bold=True)
        text(s, kx + 0.18, 2.34, 3.52, 0.44, desc, size=8.2, color=SLATE, ls=1.12)
        kx += 4.10

    rect(s, MX, 3.04, 5.78, 3.58, fill=WHITE, line=BORDER, radius=0.05)
    rect(s, MX, 3.04, 0.07, 3.58, fill=OBSIDIAN)
    text(s, 0.86, 3.20, 5.3, 0.24, "MENGAPA KEPUTUSAN RASIO PCC BERSIFAT MENGIKAT?",
         size=8.6, color=CRIMSON, bold=True, spacing=80)
    bullets(s, 0.86, 3.52, 5.32, 2.24, [
        "PCC + NAT mengikat tiap koneksi baru pada jalur awalnya hingga sesi selesai.",
        "Ubah rasio hanya berlaku bagi koneksi baru; koneksi lama tetap tertambat.",
        "Pulih terlalu cepat menambat koneksi baru di jalur rusak (kerugian panjang).",
        "Persoalan inti: seberapa asimetris ambang evakuasi dan pemulihan seharusnya?",
    ], size=9.5, color=SLATE, ls=1.22, sa=6)
    rect(s, 0.86, 5.96, 5.30, 0.48, fill=OBSIDIAN, radius=0.06)
    text(s, 1.02, 6.06, 4.98, 0.28,
         "Fokus penelitian: menentukan ambang keputusan yang terukur, bukan tebakan heuristik.",
         size=8.8, color=GOLD_LIGHT, bold=True)

    rect(s, 6.60, 3.04, 6.11, 3.58, fill=WHITE, line=BORDER, radius=0.05)
    rect(s, 6.60, 3.04, 0.07, 3.58, fill=CRIMSON)
    text(s, 6.84, 3.20, 5.65, 0.24, "BUKTI AWAL STUDI PENDAHULUAN (5 SESI, ~45 JAM)",
         size=8.6, color=CRIMSON, bold=True, spacing=80)
    clean_table(
        s, 6.84, 3.52, 5.64,
        [2.70, 1.44, 1.50],
        ["Kebijakan (Replay 13 Nov)", "Paparan E", "Perubahan F/jam"],
        [
            ("PCC statis 1:1:1", "6,62%", "0"),
            ("k-sampel-berturut", "6,24%", "55,0"),
            ("CUSUM simetris", "1,53%", "16,9"),
            ("CUSUM asimetris 4×", "0,18%", "1,6"),
        ],
        hdr_fill=OBSIDIAN, hdr_fg=WHITE, row_h=0.36, sz=8.8, hi_row=3, mono_cols={1, 2},
    )
    rect(s, 6.84, 5.42, 5.64, 1.02, fill=GOLD_PALE, line=GOLD_LIGHT, radius=0.06)
    text(s, 7.00, 5.52, 5.32, 0.22, "PELAJARAN PENTING (SESI 25 NOV · EPISODE SINGKAT ~4 DETIK)",
         size=8.0, color=GOLD, bold=True)
    text(s, 7.00, 5.76, 5.32, 0.62,
         "Asimetri tetap 8× hanya menurunkan paparan tipis (1,71% → 1,52%) sambil menahan 21% kapasitas sehat. "
         "Artinya, asimetri harus adaptif terhadap kondisi jaringan.",
         size=8.7, color=OBSIDIAN, ls=1.16)


# ---------------------------------------------------------------------------
# Slide 03 — Tinjauan Pustaka (Subbab 1.2)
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
    coords = [(MX, 1.52), (6.79, 1.52), (MX, 3.92), (6.79, 3.92)]
    for (title, sub, pro, con, col, tint), (x, y) in zip(approaches, coords):
        rect(s, x, y, 5.92, 2.22, fill=WHITE, line=BORDER, radius=0.05)
        rect(s, x, y, 0.08, 2.22, fill=col)
        text(s, x + 0.24, y + 0.12, 5.45, 0.28, title, size=11.4, color=OBSIDIAN, bold=True)
        text(s, x + 0.24, y + 0.40, 5.45, 0.22, sub, size=8.5, color=col, bold=True)
        rect(s, x + 0.24, y + 0.68, 5.45, 0.60, fill=EMERALD_PALE, radius=0.05)
        text(s, x + 0.36, y + 0.74, 5.20, 0.48, "Kelebihan: " + pro, size=8.4, color=OBSIDIAN, ls=1.14)
        rect(s, x + 0.24, y + 1.38, 5.45, 0.70, fill=tint, radius=0.05)
        text(s, x + 0.36, y + 1.44, 5.20, 0.58, "Celah: " + con, size=8.4, color=OBSIDIAN, bold=True, ls=1.14)

    rect(s, MX, 6.28, 12.09, 0.42, fill=OBSIDIAN, radius=0.05)
    text(s, 0.80, 6.36, 11.7, 0.26,
         "Kesimpulan literatur: semua alat pembentuknya sudah matang secara terpisah, tetapi titik sambungnya belum dirumuskan.",
         size=9.2, color=GOLD_LIGHT, bold=True, align=PP_ALIGN.CENTER)


# ---------------------------------------------------------------------------
# Slide 04 — Peta Posisi Penelitian
# ---------------------------------------------------------------------------
def slide_04_position_map(prs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    chrome(s, "03 · Peta Posisi Penelitian",
           "Di mana posisi penelitian ini dibanding penelitian terdahulu?",
           "Pemetaan literatur pada dua sumbu: granularitas keputusan (situs → rasio hash per-koneksi) "
           "dan dasar penentuan ambang (heuristik → konsekuensi keputusan & headroom).", 4)

    picture_fit(s, os.path.join(IMG_NOV, "02_peta_posisi.png"),
                MX, 1.48, 8.15, 5.02,
                caption="Peta posisi paper terdekat terhadap wilayah usulan (belum ditemukan studi di kuadran kanan-atas pada 50 publikasi yang ditelaah)")

    rect(s, 9.00, 1.48, 3.71, 1.62, fill=WHITE, line=BORDER, radius=0.05)
    rect(s, 9.00, 1.48, 3.71, 0.06, fill=STEEL)
    text(s, 9.20, 1.64, 3.32, 0.24, "KUADRAN KIRI & BAWAH", size=8.4, color=STEEL, bold=True, spacing=80)
    text(s, 9.20, 1.92, 3.32, 1.06,
         "Penelitian PCC praktis, SD-WAN, SRLG, dan handover LEO sudah banyak, tetapi masih memakai ambang heuristik/tetap atau berhenti pada pemilihan rute/backup.",
         size=8.7, color=SLATE, ls=1.18)

    rect(s, 9.00, 3.24, 3.71, 1.72, fill=CRIMSON_PALE, line=CRIMSON_SOFT, radius=0.05)
    rect(s, 9.00, 3.24, 3.71, 0.06, fill=CRIMSON)
    text(s, 9.20, 3.40, 3.32, 0.24, "KUADRAN KANAN-ATAS (USULAN)", size=8.4, color=CRIMSON, bold=True, spacing=70)
    text(s, 9.20, 3.68, 3.32, 1.18,
         "Menyatukan keduanya: keputusan pada level rasio hash per-koneksi yang ambangnya diturunkan langsung dari konsekuensi komitmen koneksi dan headroom kapasitas.",
         size=8.8, color=OBSIDIAN, bold=True, ls=1.18)

    rect(s, 9.00, 5.10, 3.71, 1.50, fill=OBSIDIAN, radius=0.05)
    text(s, 9.20, 5.24, 3.32, 0.22, "CATATAN PENTING", size=8.2, color=GOLD_LIGHT, bold=True, spacing=90)
    text(s, 9.20, 5.50, 3.32, 1.00,
         "Gap integrasi yang terukur: bukan klaim menemukan CUSUM atau hashing baru, melainkan menghubungkannya lewat satu patokan operasional.",
         size=8.6, color=WHITE, ls=1.18)


# ---------------------------------------------------------------------------
# Slide 05 — Letak Kontribusi & Batas Klaim
# ---------------------------------------------------------------------------
def slide_05_contribution_location(prs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    chrome(s, "04 · Letak Kontribusi (Inti Tesis)",
           "Pemisahan tegas: apa yang diadopsi vs di mana letak kebaruannya",
           "Subbab 1.2.10 & 2.5.4: kontribusi dipasang tepat pada titik sambung, bukan pada komponen tunggal.", 5)

    rect(s, MX, 1.50, 3.45, 2.30, fill=MIST, line=BORDER, radius=0.05)
    badge(s, 0.80, 1.64, 2.65, 0.28, "ADOPSI (BUKAN KLAIM NOVELTY)", fill=SLATE, fg=WHITE, size=7.6)
    bullets(s, 0.80, 2.00, 3.10, 1.70, [
        "CUSUM dua arah (alat deteksi)",
        "Histeresis ambang ganda",
        "Konsep SRLG (grup risiko)",
        "Consistent / quantized hashing",
        "Kontroler dua loop (pendukung)",
        "MikroTik PCC (aktuator uji)",
    ], size=8.5, color=SLATE, ls=1.16, sa=3)

    text(s, 4.12, 2.44, 0.34, 0.34, "→", size=20, color=CRIMSON, bold=True, align=PP_ALIGN.CENTER)

    rect(s, 4.50, 1.50, 4.78, 2.30, fill=CRIMSON_PALE, line=CRIMSON, radius=0.06, line_w=1.5)
    badge(s, 4.70, 1.64, 3.35, 0.28, "LETAK KONTRIBUSI UTAMA (TITIK SAMBUNG)", fill=CRIMSON, fg=WHITE, size=7.8)
    bullets(s, 4.70, 2.00, 4.40, 1.72, [
        "K1 · Model komitmen per-koneksi sebagai dasar konsekuensi keputusan.",
        "K2 (Terkuat) · Penurunan asimetri ambang dari konsekuensi + headroom (asimetri adaptif, bukan konstanta).",
        "K3 · Peta aksi sadar-SRLG + minimal-remap (evakuasi Starlink ke FO).",
    ], size=8.8, color=OBSIDIAN, ls=1.18, sa=4.5, bold=True)

    text(s, 9.32, 2.44, 0.34, 0.34, "→", size=20, color=EMERALD, bold=True, align=PP_ALIGN.CENTER)

    rect(s, 9.70, 1.50, 3.01, 2.30, fill=EMERALD_PALE, line=EMERALD, radius=0.05, line_w=1.0)
    badge(s, 9.88, 1.64, 2.45, 0.28, "BUKTI YANG DIUJI (K4)", fill=EMERALD, fg=WHITE, size=7.6)
    bullets(s, 9.88, 2.00, 2.68, 1.70, [
        "H1: E & F turun (U setara)",
        "H2: E turun & QoS klien naik",
        "Ablasi: tetap vs adaptif",
        "Netralitas: PCC vs nftables",
        "Replay → shadow → aktif",
    ], size=8.5, color=OBSIDIAN, ls=1.18, sa=3)

    text(s, MX, 3.96, 9.0, 0.24, "MATRIKS PEMISAHAN KONTRIBUSI PER KOMPONEN",
         size=8.6, color=OBSIDIAN, bold=True, spacing=80)
    clean_table(
        s, MX, 4.24, 12.09,
        [2.20, 3.15, 4.74, 2.00],
        ["Komponen", "Sudah Ada di Literatur", "Penambahan pada Penelitian Ini", "Status Klaim"],
        [
            ("CUSUM Dua Arah", "Deteksi optimal berbasis ARL", "Memantau degradasi & pemulihan multi-WAN per-koneksi", "Alat (Adopsi)"),
            ("Ambang Asimetris", "Handover LEO bermargin tetap", "Diturunkan dari konsekuensi per-koneksi + headroom (dinamis)", "KONTRIBUSI INTI"),
            ("Peta Aksi SRLG", "Jalur disjoint primer/backup", "Diintegrasikan ke bobot hash: Starlink buruk → FO", "Kontribusi K3"),
            ("Kuantisasi Hash", "Consistent / quantized hashing", "Diikat ke status jalur dengan perpindahan bucket minimal", "Kontribusi K3"),
            ("Kontroler 2 Loop", "Offloading controller eksternal", "Loop cepat 6 s (ringan) + loop lambat 2 menit (headroom)", "Desain Pendukung"),
        ],
        hdr_fill=OBSIDIAN, hdr_fg=WHITE, row_h=0.40, sz=8.3, hi_row=1,
    )


# ---------------------------------------------------------------------------
# Slide 06 — Rumusan Masalah, Tujuan, & Batasan
# ---------------------------------------------------------------------------
def slide_06_problem_objectives(prs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    chrome(s, "05 · Rumusan, Tujuan, & Batasan",
           "Pertanyaan penelitian, empat tujuan khusus, dan ruang lingkup",
           "Subbab 1.3, 1.5, dan 1.7: setiap tujuan khusus memetakan langsung ke kontribusi K1–K4.", 6)

    rect(s, MX, 1.50, 12.09, 1.48, fill=OBSIDIAN, radius=0.06)
    rect(s, MX, 1.50, 0.08, 1.48, fill=CRIMSON)
    text(s, 0.88, 1.60, 4.8, 0.22, "RUMUSAN MASALAH (SUBBAB 1.3)", size=8.4, color=GOLD_LIGHT, bold=True, spacing=120)
    text(s, 0.88, 1.86, 11.6, 0.60,
         "Bagaimana meningkatkan keandalan koneksi jaringan multi-WAN ketika terjadi degradasi "
         "kualitas jalur ISP berdasarkan parameter packet loss dan throughput?",
         size=12.0, color=WHITE, bold=True, ls=1.18)
    text(s, 0.88, 2.52, 11.6, 0.36,
         "Operasionalisasi (1.4–1.5): lapisan keputusan histeresis asimetris sekuensial dengan ambang adaptif "
         "pada 1 FO + 2 Starlink (menekan paparan E & frekuensi F, menjaga U, serta meningkatkan QoS klien).",
         size=8.7, color=BORDER, ls=1.14)

    objs = [
        ("T1 → K1", "Model Netral-Vendor", STEEL, STEEL_PALE,
         "Merumuskan model sistem memuat komitmen per-koneksi, aktuator hash terkuantisasi, dan metrik paparan (E), kapasitas tertahan (U), serta frekuensi rekonfigurasi (F)."),
        ("T2 → K2", "Deteksi & Ambang Adaptif", CRIMSON, CRIMSON_PALE,
         "Merancang uji CUSUM dua arah multi-target dan menurunkan ambang evakuasi serta pemulihan dari konsekuensi keputusan per-koneksi dan headroom kapasitas."),
        ("T3 → K3", "Peta Aksi & Aktuator", EMERALD, EMERALD_PALE,
         "Merancang peta aksi sadar-SRLG dan kuantisasi perubahan minimal, lalu mewujudkannya pada PCC RouterOS serta nftables Linux sebagai pembanding."),
        ("T4 → K4", "Evaluasi Berjenjang", GOLD, GOLD_PALE,
         "Mengevaluasi terhadap PCC statis, k-sampel-berturut, dan CUSUM simetris lewat replay, mode bayangan, dan produksi aktif dari sisi E, U, F, dan QoS klien."),
    ]
    ox = MX
    ow = 2.86
    og = 0.215
    for tag, title, col, tint, desc in objs:
        rect(s, ox, 3.16, ow, 2.66, fill=WHITE, line=BORDER, radius=0.05)
        rect(s, ox, 3.16, ow, 0.06, fill=col)
        badge(s, ox + 0.16, 3.34, 1.05, 0.26, tag, fill=col, size=8.0)
        text(s, ox + 0.16, 3.68, ow - 0.32, 0.28, title, size=10.4, color=OBSIDIAN, bold=True)
        text(s, ox + 0.16, 4.02, ow - 0.32, 1.66, desc, size=8.7, color=SLATE, ls=1.18)
        ox += ow + og

    rect(s, MX, 6.00, 12.09, 0.68, fill=MIST, line=BORDER, radius=0.05)
    rect(s, MX, 6.00, 0.07, 0.68, fill=SLATE)
    text(s, 0.84, 6.10, 1.60, 0.48, "BATASAN\n(SUBBAB 1.7)", size=8.0, color=OBSIDIAN, bold=True)
    text(s, 2.38, 6.10, 10.15, 0.50,
         "Diujikan pada 1 RT/RW Net (1 FO + 2 Starlink, belum diklaim umum ke enterprise) · Pengamatan via /ping M = 2 target (tanpa telemetri internal Starlink) · "
         "Penurunan ambang orde-pertama (bukan MDP eksak) · Hanya memengaruhi koneksi baru (tanpa migrasi sesi aktif).",
         size=8.4, color=SLATE, ls=1.16)


# ---------------------------------------------------------------------------
# Slide 07 — Konsep Kerja Sistem & Arsitektur Dua Skala Waktu
# ---------------------------------------------------------------------------
def slide_07_system_concept(prs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    chrome(s, "06 · Konsep Kerja Sistem",
           "Arsitektur kontroler eksternal dengan pemisahan dua skala waktu",
           "Subbab 1.2.10, 2.5.1, & 2.5.6: router fokus meneruskan paket, otak keputusan berjalan terpisah via API-SSL.", 7)

    rect(s, MX, 1.50, 12.09, 2.48, fill=WHITE, line=BORDER, radius=0.05)
    text(s, 0.82, 1.60, 7.5, 0.22, "PEMISAHAN DATA PLANE ROUTER & KONTROLER EKSTERNAL (DESAIN PENDUKUNG)",
         size=8.2, color=CRIMSON, bold=True, spacing=80)

    wans = [("WAN1 · Fiber Optic", "Jalur independen", EMERALD, EMERALD_PALE, 1.92),
            ("WAN2 · Starlink A", "SRLG Grup 1 (LEO)", STEEL, STEEL_PALE, 2.56),
            ("WAN3 · Starlink B", "SRLG Grup 1 (LEO)", STEEL, STEEL_PALE, 3.20)]
    for wt, ws, wc, wbg, wy in wans:
        rect(s, 0.84, wy, 2.38, 0.54, fill=wbg, line=wc, radius=0.08, line_w=1.0)
        text(s, 0.96, wy + 0.06, 2.15, 0.22, wt, size=8.8, color=wc, bold=True)
        text(s, 0.96, wy + 0.28, 2.15, 0.20, ws, size=7.8, color=SLATE)

    text(s, 3.26, 2.66, 0.36, 0.34, "→", size=18, color=SLATE, bold=True, align=PP_ALIGN.CENTER)

    rect(s, 3.66, 1.94, 2.52, 1.80, fill=OBSIDIAN, radius=0.06)
    text(s, 3.82, 2.06, 2.22, 0.22, "AKTUATOR (DATA PLANE)", size=7.5, color=GOLD_LIGHT, bold=True, spacing=70)
    text(s, 3.82, 2.30, 2.22, 0.30, "MikroTik RB1100AHx4", size=10.6, color=WHITE, bold=True)
    bullets(s, 3.82, 2.68, 2.22, 1.00, [
        "Menjalankan /ping per WAN",
        "Mencatat stok koneksi aktif",
        "Membagi koneksi via PCC",
        "Pembanding: Linux nftables",
    ], size=8.0, color="D0D7DE", ls=1.18, sa=2, prefix="· ")

    badge(s, 6.32, 2.60, 1.32, 0.30, "API-SSL", fill=CRIMSON, fg=WHITE, size=8.2)
    text(s, 6.24, 2.92, 1.48, 0.42, "baca kondisi jalur\ntulis rasio baru", size=7.6, color=SLATE, align=PP_ALIGN.CENTER, ls=1.08)

    rect(s, 7.82, 1.90, 4.66, 1.88, fill=IVORY, line=CRIMSON, radius=0.06, line_w=1.1)
    text(s, 7.98, 1.98, 4.35, 0.22, "SERVER CONTROLLER (DUA SKALA WAKTU)", size=7.8, color=CRIMSON, bold=True, spacing=60)
    rect(s, 7.98, 2.26, 2.14, 1.38, fill=CRIMSON_PALE, line=CRIMSON_SOFT, radius=0.06)
    text(s, 8.08, 2.34, 1.94, 0.22, "Loop Cepat (tiap 6 detik)", size=8.4, color=CRIMSON, bold=True)
    bullets(s, 8.08, 2.58, 1.94, 0.98, [
        "Ringan (tambah & banding)",
        "Akumulasi bukti CUSUM",
        "Tentukan status jalur",
        "Remap hanya saat berubah",
    ], size=7.8, color=OBSIDIAN, ls=1.16, sa=2, prefix="· ")
    rect(s, 10.22, 2.26, 2.12, 1.38, fill=STEEL_PALE, line=BORDER, radius=0.06)
    text(s, 10.32, 2.34, 1.92, 0.22, "Loop Lambat (tiap 2 menit)", size=8.4, color=STEEL, bold=True)
    bullets(s, 10.32, 2.58, 1.92, 0.98, [
        "Ukur laju & umur koneksi",
        "Hitung headroom kapasitas",
        "Perbarui ambang adaptif",
        "Kalibrasi q0 tetap terpisah",
    ], size=7.8, color=OBSIDIAN, ls=1.16, sa=2, prefix="· ")

    text(s, MX, 4.14, 9.0, 0.24, "ENAM LANGKAH ALUR KEPUTUSAN SECARA KONSEPTUAL",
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
        rect(s, sx, 4.44, sw, 1.84, fill=WHITE, line=BORDER, radius=0.05)
        rect(s, sx, 4.44, sw, 0.06, fill=sc)
        badge(s, sx + 0.14, 4.60, 0.36, 0.26, num, fill=sc, size=8.4)
        text(s, sx + 0.58, 4.61, sw - 0.70, 0.26, st, size=9.4, color=OBSIDIAN, bold=True)
        text(s, sx + 0.14, 4.94, sw - 0.28, 1.24, sd, size=8.1, color=SLATE, ls=1.16)
        sx += sw + sg

    rect(s, MX, 6.40, 12.09, 0.36, fill=EMERALD_PALE, radius=0.05)
    text(s, 0.80, 6.46, 11.7, 0.24,
         "Penyimpanan deret waktu JSONL (prasyarat uji) memungkinkan replay offline deterministik dan audit penuh setiap transisi.",
         size=8.5, color=EMERALD, bold=True, align=PP_ALIGN.CENTER)


# ---------------------------------------------------------------------------
# Slide 08 — [BARU] Detail Arsitektur 5 Lapisan & 10 Invarian Keamanan
# ---------------------------------------------------------------------------
def slide_08_architecture_layers(prs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    chrome(s, "07 · Detail Arsitektur Sistem",
           "Lima lapisan tanggung jawab dan invarian keamanan operasional",
           "Pemetaan Arsitektur (C4 Level 2): isolasi tegas antara jalur data router, lapisan keputusan, dan gerbang keamanan.", 8)

    picture_fit(s, os.path.join(IMG_ARS, "02_container.png"),
                MX, 1.48, 7.15, 4.86,
                caption="Diagram Container Kontroler Eksternal (14 komponen terpisah, satu penulis tunggal ke router)")

    # Right top: 5 Layers compact table
    text(s, 8.00, 1.48, 4.70, 0.22, "LIMA LAPISAN ARSITEKTUR (L1 – L5)",
         size=8.4, color=CRIMSON, bold=True, spacing=80)
    clean_table(
        s, 8.00, 1.74, 4.71,
        [1.15, 2.50, 1.06],
        ["Lapisan", "Peran Inti", "Tulis Router?"],
        [
            ("L1 Data", "PCC, mangle, NAT, forwarding", "Eksekusi"),
            ("L2 Sensing", "Probe M=2, LLR biner", "Tidak"),
            ("L3 Decision", "CUSUM, ambang, SRLG, Q_N", "Tidak"),
            ("L4 Actuation", "Safety supervisor + adapter", "YA (Tunggal)"),
            ("L5 Observe", "Store, audit E/U/F, slow loop", "Tidak"),
        ],
        hdr_fill=OBSIDIAN, hdr_fg=WHITE, row_h=0.36, sz=8.0, hi_row=3,
    )

    # Right bottom: Core Safety Invariants
    rect(s, 8.00, 4.02, 4.71, 2.66, fill=OBSIDIAN, radius=0.06)
    rect(s, 8.00, 4.02, 0.08, 2.66, fill=GOLD)
    text(s, 8.22, 4.14, 4.35, 0.24, "INVARIAN KEAMANAN WAJIB (FAIL-SAFE)",
         size=8.2, color=GOLD_LIGHT, bold=True, spacing=80)
    bullets(s, 8.22, 4.44, 4.35, 2.16, [
        "Data plane mandiri: kontroler mati → router tetap meneruskan trafik dengan peta terakhir.",
        "Satu penulis tunggal: hanya Actuator Adapter yang memegang kredensial tulis API-SSL.",
        "Tidak ada tulis tanpa transisi & setiap perubahan diverifikasi baca-balik (read-back).",
        "Fail-safe nominal: state korup atau API gagal berulang → rollback seketika ke 1:1:1.",
        "Waktu monotonik: urutan CUSUM memakai indeks siklus, bukan jam dinding.",
    ], size=8.1, color=WHITE, ls=1.16, sa=3.5)


# ---------------------------------------------------------------------------
# Slide 09 — [BARU] Skema Data, Kolektor Baseline, & Replay Deterministik
# ---------------------------------------------------------------------------
def slide_09_data_collector_replay(prs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    chrome(s, "08 · Skema Data & Kolektor Baseline",
           "Enam jenis rekaman deret waktu sebagai fondasi audit & replay",
           "Subbab 2.5.2 (Gambar 9, Tabel 4): karena CUSUM bergantung pada urutan waktu, rekaman deret waktu adalah syarat mutlak.", 9)

    picture_fit(s, os.path.join(IMG_G, "erd_monokrom_link_probe_cusum.png"),
                MX, 1.48, 6.85, 4.90,
                caption="Gambar 9 · Relasi Entitas & Alur Data: Kolektor Baseline → Lapisan Keputusan → Audit")

    # Right top: 6 record groups
    rect(s, 7.68, 1.48, 5.03, 2.68, fill=WHITE, line=BORDER, radius=0.05)
    rect(s, 7.68, 1.48, 5.03, 0.06, fill=STEEL)
    text(s, 7.88, 1.62, 4.65, 0.24, "ENAM REKAMAN DATA (4 KOLEKTOR + 2 KEPUTUSAN)",
         size=8.2, color=STEEL, bold=True, spacing=70)
    bullets(s, 7.88, 1.92, 4.65, 2.16, [
        "probe: rtt_ms, loss, status buruk per target (tiap 6 detik).",
        "connection_stock: jumlah koneksi aktif & laju baru untuk loop lambat.",
        "mangle: konfigurasi rasio & pemetaan bucket PCC aktif.",
        "interface: delta byte rx+tx untuk menghitung bobot & utilisasi WAN.",
        "statistik_cusum: barisan S↓, S↑, pola biner y, dan nilai LLR ℓ.",
        "decision_log: status jalur, diff bucket, latency_ms, & mode (shadow/aktif).",
    ], size=8.2, color=SLATE, ls=1.18, sa=3.5)

    # Right bottom: Deterministic Replay & Data Hygiene
    rect(s, 7.68, 4.30, 5.03, 2.38, fill=EMERALD_PALE, line=EMERALD, radius=0.05, line_w=1.0)
    badge(s, 7.88, 4.44, 3.20, 0.26, "REPLAY DETERMINISTIK TERBUKTI", fill=EMERALD, fg=WHITE, size=7.8)
    bullets(s, 7.88, 4.80, 4.65, 1.80, [
        "Rekaman lapangan: 19 sesi (~106 jam efektif, 896.721 probe) dalam format JSONL terindeks.",
        "Mesin replay menjalankan kebijakan A, B, C, dan D pada deret siklus yang 100% identik.",
        "Hash keluaran SHA identik antar-run → selisih E, U, F murni akibat aturan keputusan.",
        "Peningkatan fase implementasi: pisah entitas parameter (λ, H, ν) & indeks jendela median 900 s.",
    ], size=8.2, color=OBSIDIAN, ls=1.18, sa=3.5)


# ---------------------------------------------------------------------------
# Slide 10 — [BARU] Mekanisme CUSUM Dua Arah, LLR Biner, & Asimetri Bawaan
# ---------------------------------------------------------------------------
def slide_10_cusum_mechanism(prs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    chrome(s, "09 · Mekanisme Deteksi Sekuensial",
           "CUSUM dua arah, pembobotan LLR biner, dan asimetri informasi bawaan",
           "Subbab 1.2.6–1.2.7 & 2.5.3: bagaimana pola 2 target probe diubah menjadi bukti statistik terakumulasi.", 10)

    # Top Left: Binary Observation & 2-value LLR
    rect(s, MX, 1.48, 5.90, 2.38, fill=WHITE, line=BORDER, radius=0.05)
    rect(s, MX, 1.48, 5.90, 0.06, fill=CRIMSON)
    badge(s, 0.82, 1.62, 3.30, 0.26, "1 · POLA PROBE M = 2 TARGET → LLR", fill=CRIMSON, fg=WHITE, size=7.8)
    bullets(s, 0.82, 1.96, 5.52, 1.82, [
        "Tiap siklus Δt = 6 s, satu WAN mem-ping 2 target publik (pola y ∈ {00, 01, 10, 11}).",
        "Satu target dinilai buruk jika paket hilang atau RTT > median bergulir 900 s + 30 ms.",
        "Model campuran q₁(y) = p₁·1{y=11} + (1−p₁)·q₀(y) menghasilkan LLR sangat ringan:",
        "Pola non-11 (normal/parsial) → ℓ = ln(0,75) = −0,288; Pola 11 (keduanya buruk) → ℓ ≈ +6,11 (LEO).",
        "Implikasi: dua target buruk serentak memberi bobot bukti ~21× lebih tajam dari 1 sampel sehat.",
    ], size=8.3, color=SLATE, ls=1.18, sa=3.5)

    # Top Right: Two-sided CUSUM update rule
    rect(s, 6.80, 1.48, 5.91, 2.38, fill=WHITE, line=BORDER, radius=0.05)
    rect(s, 6.80, 1.48, 5.91, 0.06, fill=STEEL)
    badge(s, 7.00, 1.62, 3.20, 0.26, "2 · PEMBARUAN CUSUM DUA ARAH", fill=STEEL, fg=WHITE, size=7.8)

    rect(s, 7.00, 1.98, 5.50, 0.68, fill=CRIMSON_PALE, radius=0.06)
    text(s, 7.14, 2.04, 5.22, 0.22, "Saat SEHAT (deteksi degradasi):", size=8.4, color=CRIMSON, bold=True)
    text(s, 7.14, 2.28, 5.22, 0.30, "S↓(k) = max(0, S↓(k−1) + ℓ(yₖ))   →  evakuasi jika S↓ ≥ h↓, lalu reset 0",
         size=8.3, color=OBSIDIAN, bold=True, font=MONO)

    rect(s, 7.00, 2.74, 5.50, 0.68, fill=EMERALD_PALE, radius=0.06)
    text(s, 7.14, 2.80, 5.22, 0.22, "Saat DIEVAKUASI (deteksi pemulihan):", size=8.4, color=EMERALD, bold=True)
    text(s, 7.14, 3.04, 5.22, 0.30, "S↑(k) = max(0, S↑(k−1) − ℓ(yₖ))   →  pulih jika S↑ ≥ h↑, lalu reset 0",
         size=8.3, color=OBSIDIAN, bold=True, font=MONO)

    text(s, 7.00, 3.50, 5.50, 0.30,
         "Lantai nol mencegah bukti usang menumpuk; reset saat transisi membersihkan memori sisi lama.",
         size=8.1, color=SLATE, italic=True)

    # Bottom: Real window comparison + Intrinsic Information Asymmetry
    rect(s, MX, 4.02, 7.42, 2.68, fill=WHITE, line=BORDER, radius=0.05)
    text(s, 0.82, 4.14, 7.05, 0.24, "JEJAK NYATA PADA ETHER1-ISP-A (17 NOV 2026 · h↓=16,5 / h↑=66,0)",
         size=8.2, color=OBSIDIAN, bold=True, spacing=60)
    clean_table(
        s, 0.82, 4.44, 7.02,
        [1.15, 0.55, 0.85, 1.05, 0.90, 1.32, 1.20],
        ["UTC", "Buruk", "LLR ℓ", "S↓", "S↑", "CUSUM Asim.", "k-Sampel (k=3)"],
        [
            ("13:23:00", "1", "+2,84", "2,84", "0", "SEHAT", "SEHAT"),
            ("13:23:12", "2", "+6,83", "12,50", "0", "SEHAT", "DIEVAKUASI"),
            ("13:23:18", "2", "+6,83", "19,33 ≥ h↓", "0", "DIEVAKUASI", "DIEVAKUASI"),
            ("13:23:30", "0", "−1,15", "0 (reset)", "1,15", "DIEVAKUASI", "DIEVAKUASI"),
            ("13:23:36", "0", "−1,15", "0", "2,30", "Tunggu h↑=66", "Cepat pulih"),
        ],
        hdr_fill=OBSIDIAN, hdr_fg=WHITE, row_h=0.35, sz=7.8, hi_row=2, mono_cols={0, 1, 2, 3, 4},
    )

    rect(s, 8.26, 4.02, 4.45, 2.68, fill=OBSIDIAN, radius=0.06)
    rect(s, 8.26, 4.02, 4.45, 0.06, fill=GOLD)
    text(s, 8.46, 4.16, 4.05, 0.24, "ASIMETRI INFORMASI BAWAAN", size=8.4, color=GOLD_LIGHT, bold=True, spacing=80)
    text(s, 8.46, 4.46, 4.05, 1.24,
         "Divergensi Kullback–Leibler tidak simetris: satu pola 11 langsung melompatkan S↓, "
         "sedangkan pemulihan harus dikumpulkan perlahan lewat deretan pola 00 (D↓ ≫ D↑).",
         size=8.6, color=WHITE, ls=1.20)
    rect(s, 8.46, 5.76, 4.05, 0.74, fill="2A1A1D", line=GOLD, radius=0.05)
    text(s, 8.60, 5.84, 3.78, 0.58,
         "Rasio tunda bawaan Tabel 6:\nFO: 6,6×  ·  Starlink A: 2,7×  ·  Starlink B: 2,8×\n(bahkan sebelum h↑ diperbesar oleh ambang adaptif!)",
         size=8.0, color=GOLD_LIGHT, bold=True, ls=1.18)


# ---------------------------------------------------------------------------
# Slide 11 — Konsep Inti: Mengapa Asimetris, Kapan Adaptif, & SRLG Minimal-Remap
# ---------------------------------------------------------------------------
def slide_11_core_concept(prs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    chrome(s, "10 · Konsep Inti Usulan (K1–K3)",
           "Mengapa ambang harus asimetris, kapan ia berubah, dan bagaimana dieksekusi",
           "Subbab 2.5.4–2.5.5: inti kebaruan dijelaskan secara konseptual — dari komitmen koneksi ke eksekusi bucket PCC.", 11)

    rect(s, MX, 1.50, 5.90, 2.64, fill=WHITE, line=BORDER, radius=0.05)
    rect(s, MX, 1.50, 5.90, 0.06, fill=CRIMSON)
    badge(s, 0.82, 1.64, 2.75, 0.26, "1 · MENGAPA HARUS ASIMETRIS?", fill=CRIMSON, fg=WHITE, size=8.0)
    text(s, 0.82, 1.98, 5.50, 0.24, "Konsekuensi dua jenis kesalahan tidak setara:", size=9.4, color=OBSIDIAN, bold=True)

    rect(s, 0.82, 2.28, 2.66, 1.30, fill=STEEL_PALE, radius=0.06)
    text(s, 0.94, 2.36, 2.42, 0.22, "Evakuasi (Cepat)", size=9.2, color=STEEL, bold=True)
    text(s, 0.94, 2.62, 2.42, 0.90,
         "Salah evakuasi hanya menahan kapasitas sesaat. Terlambat evakuasi mengirim koneksi baru ke jalur rusak.",
         size=8.5, color=SLATE, ls=1.16)

    rect(s, 3.64, 2.28, 2.66, 1.30, fill=CRIMSON_PALE, radius=0.06)
    text(s, 3.76, 2.36, 2.42, 0.22, "Pemulihan (Lebih Hati-hati)", size=9.2, color=CRIMSON, bold=True)
    text(s, 3.76, 2.62, 2.42, 0.90,
         "Pulih prematur MENAMBAT koneksi baru pada jalur yang masih buruk sepanjang umur koneksinya.",
         size=8.5, color=OBSIDIAN, bold=True, ls=1.16)

    text(s, 0.82, 3.68, 5.50, 0.36,
         "⇒ Komitmen per-koneksi menuntut syarat pemulihan lebih ketat daripada evakuasi.",
         size=8.6, color=CRIMSON_DARK, bold=True, ls=1.14)

    rect(s, 6.80, 1.50, 5.91, 2.64, fill=WHITE, line=BORDER, radius=0.05)
    rect(s, 6.80, 1.50, 5.91, 0.06, fill=EMERALD)
    badge(s, 7.00, 1.64, 2.95, 0.26, "2 · SEBERAPA BESAR ASIMETRINYA?", fill=EMERALD, fg=WHITE, size=8.0)
    text(s, 7.00, 1.98, 5.50, 0.24, "Disesuaikan otomatis oleh kapasitas cadangan (headroom):", size=9.4, color=OBSIDIAN, bold=True)

    rect(s, 7.00, 2.28, 5.50, 0.60, fill=EMERALD_PALE, radius=0.06)
    text(s, 7.14, 2.34, 5.24, 0.48,
         "Kapasitas LONGGAR (jam normal): menahan kapasitas murah → asimetri BESAR agar pemulihan pasti.",
         size=8.5, color=OBSIDIAN, ls=1.16)

    rect(s, 7.00, 2.96, 5.50, 0.62, fill=GOLD_PALE, radius=0.06)
    text(s, 7.14, 3.02, 5.24, 0.50,
         "Kapasitas SEMPIT (jam sibuk): menahan kapasitas mahal → asimetri MENGECIL otomatis.",
         size=8.5, color=OBSIDIAN, bold=True, ls=1.16)

    text(s, 7.00, 3.68, 5.50, 0.36,
         "⇒ Satuan keputusan: koneksi-detik & kapasitas-detik (bukan uang); diperbarui tiap 2 menit.",
         size=8.5, color=EMERALD, bold=True, ls=1.14)

    rect(s, MX, 4.30, 12.09, 2.38, fill=WHITE, line=BORDER, radius=0.05)
    rect(s, MX, 4.30, 0.08, 2.38, fill=STEEL)
    badge(s, 0.86, 4.44, 3.55, 0.26, "3 · EKSEKUSI: PETA AKSI SRLG + MINIMAL-REMAP", fill=STEEL, fg=WHITE, size=8.0)

    text(s, 0.86, 4.78, 5.6, 0.22, "Contoh konkret N = 3 bucket PCC (nominal 1:1:1) saat Starlink A dievakuasi:",
         size=8.8, color=OBSIDIAN, bold=True)
    for i, (bl, bd, bc, bbg) in enumerate([("3/0", "FO", EMERALD, EMERALD_PALE),
                                           ("3/1", "SL-A", STEEL, STEEL_PALE),
                                           ("3/2", "SL-B", STEEL, STEEL_PALE)]):
        bx = 0.86 + i * 1.12
        rect(s, bx, 5.10, 1.02, 0.60, fill=bbg, line=bc, radius=0.08, line_w=1.0)
        text(s, bx, 5.14, 1.02, 0.22, bl, size=8.0, color=MUTED, bold=True, align=PP_ALIGN.CENTER, font=MONO)
        text(s, bx, 5.36, 1.02, 0.26, bd, size=9.6, color=bc, bold=True, align=PP_ALIGN.CENTER, font=MONO)

    text(s, 4.26, 5.24, 0.56, 0.34, "⇒", size=20, color=CRIMSON, bold=True, align=PP_ALIGN.CENTER)

    for i, (bl, bd, bc, bbg, chg) in enumerate([("3/0", "FO (tetap)", EMERALD, EMERALD_PALE, False),
                                                ("3/1", "FO (PINDAH)", CRIMSON, CRIMSON_PALE, True),
                                                ("3/2", "SL-B (tetap)", STEEL, STEEL_PALE, False)]):
        bx = 4.86 + i * 1.24
        rect(s, bx, 5.10, 1.14, 0.60, fill=bbg, line=bc, radius=0.08, line_w=(1.6 if chg else 1.0))
        text(s, bx, 5.14, 1.14, 0.22, bl, size=8.0, color=(CRIMSON if chg else MUTED), bold=True, align=PP_ALIGN.CENTER, font=MONO)
        text(s, bx, 5.36, 1.14, 0.26, bd, size=8.0, color=bc, bold=True, align=PP_ALIGN.CENTER, font=MONO)

    text(s, 0.86, 5.82, 7.65, 0.68,
         "Hanya 1 bucket (3/1) dipindah ke FO (bukan ke Starlink B karena berbagi SRLG). "
         "Bucket 3/0 & 3/2 tidak berubah, dan koneksi aktif tetap berjalan utuh.",
         size=8.7, color=SLATE, ls=1.18)

    rect(s, 8.76, 4.46, 3.74, 2.04, fill=OBSIDIAN, radius=0.06)
    text(s, 8.94, 4.58, 3.40, 0.22, "ATURAN RINGKAS PETA AKSI", size=8.2, color=GOLD_LIGHT, bold=True, spacing=80)
    bullets(s, 8.94, 4.86, 3.40, 1.54, [
        "Starlink buruk → alihkan ke FO (hindari SRLG).",
        "FO buruk → bagi merata ke Starlink sehat.",
        "Semua buruk → pertahankan rasio nominal.",
        "Aktuator netral: PCC RouterOS & Linux nftables.",
    ], size=8.3, color=WHITE, ls=1.18, sa=4, prefix="▪ ")


# ---------------------------------------------------------------------------
# Slide 12 — [BARU] Formulasi Ambang Adaptif & Metrik Frontier (E, U, F)
# ---------------------------------------------------------------------------
def slide_12_formulation_metrics(prs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    chrome(s, "11 · Formulasi Ambang & Metrik Evaluasi",
           "Penurunan ambang orde-pertama dan tiga metrik frontier (E, U, F)",
           "Subbab 2.5.4 & 2.7.1: menjembatani teori economic design of control charts dengan evaluasi empiris yang adil.", 12)

    # Top Left: First-order optimal threshold derivation
    rect(s, MX, 1.50, 6.20, 2.74, fill=WHITE, line=BORDER, radius=0.05)
    rect(s, MX, 1.50, 6.20, 0.06, fill=CRIMSON)
    badge(s, 0.82, 1.64, 3.65, 0.26, "TURUNAN AMBANG ORDE-PERTAMA (2.5.4)", fill=CRIMSON, fg=WHITE, size=7.8)

    rect(s, 0.82, 2.00, 5.78, 0.62, fill=OBSIDIAN, radius=0.06)
    text(s, 0.96, 2.08, 5.50, 0.46,
         "h*  ≈  ln(  C_salah · D  /  (ν · Δt · C_tunda)  )",
         size=12.0, color=GOLD_LIGHT, bold=True, font=MONO, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)

    bullets(s, 0.82, 2.72, 5.78, 1.44, [
        "Meminimalkan biaya harapan per siklus: (C_salah × laju alarm palsu) + (C_tunda × tunda).",
        "Karena ARL ≈ e^h dan tunda τ ≈ h/D, ambang h* bergantung secara logaritmik pada rasio biaya.",
        "Stabil alami: perubahan rasio biaya 10× hanya menggeser ambang sebesar ln(10) ≈ 2,3 nat.",
        "Satuan: koneksi-detik & kapasitas-detik (bukan uang); faktor β(H) mengecilkan asimetri saat H sempit.",
    ], size=8.2, color=SLATE, ls=1.18, sa=3)

    # Top Right: Why h↑ > h↓ mathematically
    rect(s, 7.04, 1.50, 5.67, 2.74, fill=WHITE, line=BORDER, radius=0.05)
    rect(s, 7.04, 1.50, 5.67, 0.06, fill=STEEL)
    badge(s, 7.24, 1.64, 3.55, 0.26, "SUMBER ASIMETRI WAKTU & PARAMETER", fill=STEEL, fg=WHITE, size=7.8)
    bullets(s, 7.24, 2.00, 5.28, 2.12, [
        "Salah pulih menambat λ·w koneksi selama sisa umur sesi E[min(L, G)] → biaya tunda/salah tinggi.",
        "Salah evakuasi hanya menahan kapasitas jalur selama siklus evakuasi → jauh lebih ringan saat H longgar.",
        "Parameter loop lambat (tiap 2 menit): laju koneksi baru λ, umur sesi L, sisa gangguan G, & headroom H.",
        "Koreksi penting: parameter q₀ (distribusi normal) TIDAK diubah di loop lambat, hanya lewat kalibrasi berlabel.",
    ], size=8.3, color=SLATE, ls=1.20, sa=4)

    # Bottom: 3 Evaluation Metrics (E, U, F) + Frontier E-U
    text(s, MX, 4.38, 10.0, 0.24, "TIGA METRIK UTAMA EVALUASI & PRINSIP FRONTIER E–U (SUBBAB 2.7.1)",
         size=8.4, color=OBSIDIAN, bold=True, spacing=80)

    metrics = [
        ("E · Paparan Beban", "Σ wᵢ · #[buruk ∧ SEHAT] / Σ wᵢ · nᵢ",
         "Fraksi beban yang tetap dikirim ke jalur sedang terdegradasi. Target: SERENDAH mungkin.", CRIMSON, CRIMSON_PALE),
        ("U · Kapasitas Tertahan", "Σ wᵢ · #[sehat ∧ DIEVAKUASI] / Σ wᵢ · nᵢ",
         "Fraksi kapasitas sehat yang sengaja ditahan akibat sikap konservatif. Harga dari penurunan E.", GOLD, GOLD_PALE),
        ("F · Frekuensi Rekonfigurasi", "Jumlah perubahan pemetaan / jam",
         "Seberapa sering peta PCC/status berubah. Target: RENDAH agar tidak memicu osilasi (flapping).", EMERALD, EMERALD_PALE),
    ]
    mx = MX
    mw = 3.88
    for mt, mf, md, mc, mbg in metrics:
        rect(s, mx, 4.68, mw, 1.98, fill=WHITE, line=BORDER, radius=0.05)
        rect(s, mx, 4.68, mw, 0.06, fill=mc)
        text(s, mx + 0.16, 4.82, mw - 0.32, 0.26, mt, size=10.2, color=mc, bold=True)
        rect(s, mx + 0.16, 5.14, mw - 0.32, 0.42, fill=mbg, radius=0.05)
        text(s, mx + 0.22, 5.20, mw - 0.44, 0.30, mf, size=8.2, color=OBSIDIAN, bold=True, font=MONO, align=PP_ALIGN.CENTER)
        text(s, mx + 0.16, 5.64, mw - 0.32, 0.92, md, size=8.3, color=SLATE, ls=1.18)
        mx += mw + 0.225


# ---------------------------------------------------------------------------
# Slide 13 — Bukti Pengamatan Nyata 106 Jam: Starlink A (Gambar 4)
# ---------------------------------------------------------------------------
def slide_13_starlink_a_106h(prs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    chrome(s, "12 · Bukti Data Nyata (106 Jam)",
           "Histeresis asimetris menekan perubahan status Starlink A hingga 84,5%",
           "Rekaman lapangan 13 November s.d. 3 Desember 2026 (105,8 jam efektif, 19 sesi): "
           "asimetri menahan pemulihan semu saat gangguan beruntun.", 13)

    picture_fit(s, os.path.join(IMG_G, "gambar4_perbandingan_histeresis.png"),
                MX, 1.48, 8.20, 4.98,
                caption="Gambar 4 · Starlink A (ether1-ISP-A) · 13 Nov s.d. 3 Des 2026 (105,8 jam efektif)")

    rect(s, 9.04, 1.48, 3.67, 3.44, fill=WHITE, line=BORDER, radius=0.05)
    rect(s, 9.04, 1.48, 3.67, 0.06, fill=CRIMSON)
    text(s, 9.24, 1.64, 3.30, 0.24, "PERUBAHAN STATUS DALAM 105,8 JAM", size=8.1, color=CRIMSON, bold=True, spacing=60)

    bars = [
        ("k-berturut (k = 3)", "387  (3,66 / jam)", CRIMSON, 1.00),
        ("CUSUM simetris (h = 12)", "79   (0,75 / jam · −79,6%)", GOLD, 79 / 387.0),
        ("CUSUM asimetris (12 / 48)", "60   (0,57 / jam · −84,5%)", EMERALD, 60 / 387.0),
    ]
    by = 2.02
    for blbl, vtxt, bcol, frac in bars:
        text(s, 9.24, by, 3.25, 0.22, blbl, size=8.8, color=OBSIDIAN, bold=True)
        rect(s, 9.24, by + 0.25, 3.25, 0.24, fill=MIST, radius=0.15)
        rect(s, 9.24, by + 0.25, max(0.32, 3.25 * frac), 0.24, fill=bcol, radius=0.15)
        text(s, 9.24, by + 0.54, 3.25, 0.22, vtxt, size=8.3, color=bcol, bold=True, font=MONO)
        by += 0.92

    rect(s, 9.04, 5.06, 3.67, 1.64, fill=OBSIDIAN, radius=0.05)
    text(s, 9.24, 5.20, 3.30, 0.22, "ARTI PRAKTIS DI LAPANGAN", size=8.2, color=GOLD_LIGHT, bold=True, spacing=80)
    text(s, 9.24, 5.48, 3.30, 1.12,
         "Aturan hitungan tetap berulang kali bolak-balik saat gangguan beruntun. "
         "CUSUM asimetris memotong osilasi secara tajam sambil menjaga alarm palsu rendah (0,34/jam pada kondisi bersih).",
         size=8.5, color=WHITE, ls=1.18)


# ---------------------------------------------------------------------------
# Slide 14 — Bukti Pemantauan Serentak 3 Jalur (Lampiran 2)
# ---------------------------------------------------------------------------
def slide_14_three_links(prs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    chrome(s, "13 · Pemantauan Tiga Jalur (Lampiran 2)",
           "896.721 probe lintas 3 WAN: bukti visual SRLG & degradasi FO",
           "Pemantauan serentak (13 Nov – 3 Des 2026): Starlink A & B jatuh bersama, "
           "sedangkan FO jauh lebih bersih namun memiliki gangguan independen.", 14)

    picture_fit(s, os.path.join(IMG_G, "gambar4_fo_perbandingan_histeresis.png"),
                MX, 1.48, 5.88, 3.40,
                caption="Gambar 12 · Fiber Optic (FO) · 106,0 jam · alarm palsu bersih 0,00/jam")
    picture_fit(s, os.path.join(IMG_G, "gambar4_starlink_b_perbandingan_histeresis.png"),
                6.82, 1.48, 5.88, 3.40,
                caption="Gambar 13 · Starlink B · 106,0 jam · pita gangguan sejajar dengan Starlink A (SRLG)")

    clean_table(
        s, MX, 5.24, 12.09,
        [2.02, 1.25, 1.45, 2.15, 2.25, 2.97],
        ["Jalur WAN (19 Sesi)", "Durasi", "Alarm Palsu", "k-berturut (k=3)", "CUSUM sim. (h=12)", "CUSUM asim. (12/48) · Rasio Bawaan"],
        [
            ("Fiber Optic (FO)", "106,0 jam", "0,00 / jam", "45 (0,42/jam)", "37 (0,35/jam)", "36 (0,34/jam) · tunda pulih 6,6×"),
            ("Starlink A", "105,8 jam", "0,34 / jam", "387 (3,66/jam)", "79 (0,75/jam)", "60 (0,57/jam) · tunda pulih 2,7×"),
            ("Starlink B", "106,0 jam", "0,33 / jam", "320 (3,02/jam)", "60 (0,57/jam)", "50 (0,47/jam) · tunda pulih 2,8×"),
        ],
        hdr_fill=OBSIDIAN, hdr_fg=WHITE, row_h=0.36, sz=8.3, mono_cols={1, 2, 3, 4},
    )


# ---------------------------------------------------------------------------
# Slide 15 — [BARU] Sintesis 7 Temuan Pra-Penelitian & Kesiapan Desain
# ---------------------------------------------------------------------------
def slide_15_preresearch_synthesis(prs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    chrome(s, "14 · Sintesis Pra-Penelitian",
           "Tujuh temuan empiris dan item terbuka menuju implementasi aktif",
           "Pembahasan Pra-Penelitian (20 file baseline, ~550 MB): mengapa setiap pilihan desain berangkat dari data nyata.", 15)

    # Left: 7 empirical findings
    rect(s, MX, 1.50, 7.15, 5.18, fill=WHITE, line=BORDER, radius=0.05)
    rect(s, MX, 1.50, 7.15, 0.06, fill=CRIMSON)
    text(s, 0.84, 1.64, 6.70, 0.24, "TUJUH TEMUAN KUNCI PRA-PENELITIAN", size=8.4, color=CRIMSON, bold=True, spacing=80)

    findings = [
        ("1. Masalah empiris nyata:", "PCC statis mengirim 6,62% beban (replay 13 Nov) ke jalur yang terbukti buruk."),
        ("2. Dilema asimetri:", "Asimetri 4× menekan E tajam (0,18%), tetapi 8× menahan 21% kapasitas sehat → butuh adaptif."),
        ("3. Bukti SRLG:", "Korelasi degradasi Starlink A & B tinggi (0,57–0,78), sedangkan terhadap FO mendekati nol."),
        ("4. Autokorelasi LEO 15 s:", "ACF lag 15 s tinggi (0,72–0,96) akibat jadwal rekonfigurasi satelit Starlink."),
        ("5. Gangguan berdurasi detik:", "Banyak episode singkat (~2,6–4 s) → aturan hitungan tetap memicu osilasi."),
        ("6. Heterogenitas jalur:", "Jitter FO (~0,3 ms) vs LEO (~6 ms) sangat kontras → kalibrasi q₀/q₁ wajib per jalur."),
        ("7. Replay deterministik:", "Hash SHA identik antar-eksekusi → menjamin pembandingan A/B/C/D bebas bias masukan."),
    ]
    fy = 1.98
    for ft, fd in findings:
        rect(s, 0.84, fy, 6.72, 0.58, fill=(MIST if findings.index((ft, fd)) % 2 == 0 else WHITE), radius=0.04)
        text(s, 0.96, fy + 0.05, 6.48, 0.22, ft, size=8.4, color=OBSIDIAN, bold=True)
        text(s, 0.96, fy + 0.27, 6.48, 0.26, fd, size=8.1, color=SLATE, ls=1.12)
        fy += 0.65

    # Right top: Design Parameters Ready
    rect(s, 8.00, 1.50, 4.71, 2.38, fill=EMERALD_PALE, line=EMERALD, radius=0.05, line_w=1.0)
    badge(s, 8.18, 1.64, 3.25, 0.26, "PARAMETER DESAIN SIAP UJI", fill=EMERALD, fg=WHITE, size=7.8)
    bullets(s, 8.18, 1.98, 4.36, 1.80, [
        "Siklus Δt = 6 s · Aturan buruk: loss atau RTT > med₉₀₀ + 30 ms.",
        "Target publik M = 2 per WAN → LLR biner terkalibrasi per jalur.",
        "Titik awal h↓ via sapuan target ARL = 720 siklus; h↑ awal = 4× h↓.",
        "Gerbang go-live: mode bayangan (write = 0) 100% stabil ≥ 24 jam.",
    ], size=8.2, color=OBSIDIAN, ls=1.18, sa=4)

    # Right bottom: 4 Open Items (Honesty!)
    rect(s, 8.00, 4.04, 4.71, 2.64, fill=GOLD_PALE, line=GOLD, radius=0.05, line_w=1.0)
    badge(s, 8.18, 4.18, 3.65, 0.26, "4 ITEM TERBUKA (SEBELUM PRODUKSI)", fill=GOLD, fg=WHITE, size=7.8)
    bullets(s, 8.18, 4.52, 4.36, 2.06, [
        "Verifikasi fisik pemetaan interface → FO vs Starlink A/B.",
        "Penambahan log cuaca/insiden untuk stratifikasi non-operasional.",
        "Aktivasi pembacaan conntrack ≥120 s untuk headroom hidup H(t).",
        "Uji autokorelasi residual (AR-CUSUM / window-limited) untuk ARL.",
    ], size=8.2, color=OBSIDIAN, ls=1.18, sa=4)


# ---------------------------------------------------------------------------
# Slide 16 — Hipotesis, Validasi Bertahap Aman, & Jadwal NDLC
# ---------------------------------------------------------------------------
def slide_16_evaluation_ndlc(prs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    chrome(s, "15 · Pengujian & Metodologi NDLC",
           "Rencana pembuktian hipotesis, ablasi, dan jadwal 3 bulan",
           "Subbab 1.4 & Bab II (Tabel 1, 8, 9): pengujian bertahap yang aman bagi pelanggan "
           "sekaligus menguji kebaruan (H1) dan manfaat klien (H2).", 16)

    rect(s, MX, 1.50, 5.90, 1.66, fill=WHITE, line=BORDER, radius=0.05)
    rect(s, MX, 1.50, 0.08, 1.66, fill=CRIMSON)
    badge(s, 0.84, 1.62, 2.50, 0.25, "H1 · MENGUJI KEBARUAN (TESIS)", fill=CRIMSON, fg=WHITE, size=7.8)
    text(s, 0.84, 1.94, 5.50, 0.70,
         "Ambang adaptif menurunkan paparan E dan frekuensi rekonfigurasi F dibanding k-sampel (B) "
         "dan CUSUM simetris (C) pada tingkat kapasitas tertahan U yang setara.",
         size=8.8, color=OBSIDIAN, ls=1.16)
    text(s, 0.84, 2.72, 5.50, 0.34,
         "Dilengkapi analisis sensitivitas rasio tetap (×2, ×4, ×8) untuk memisahkan efek asimetris vs adaptif.",
         size=8.0, color=CRIMSON, bold=True, ls=1.12)

    rect(s, 6.80, 1.50, 5.91, 1.66, fill=WHITE, line=BORDER, radius=0.05)
    rect(s, 6.80, 1.50, 0.08, 1.66, fill=STEEL)
    badge(s, 7.02, 1.62, 2.65, 0.25, "H2 · MENGUJI MANFAAT KLIEN", fill=STEEL, fg=WHITE, size=7.8)
    text(s, 7.02, 1.94, 5.50, 0.70,
         "Sistem usulan (D) menurunkan paparan E serta meningkatkan QoS klien (penurunan delay, jitter, "
         "dan packet loss, serta throughput lebih tinggi) dibanding PCC statis 1:1:1 (A) saat degradasi.",
         size=8.8, color=OBSIDIAN, ls=1.16)
    text(s, 7.02, 2.72, 5.50, 0.34,
         "Uji statistik: Shapiro–Wilk → uji-t/Wilcoxon (berpasangan) & Mann–Whitney U (produksi), α = 0,05 + CI 95%.",
         size=8.0, color=STEEL, bold=True, ls=1.12)

    rect(s, MX, 3.32, 5.90, 3.36, fill=WHITE, line=BORDER, radius=0.05)
    rect(s, MX, 3.32, 5.90, 0.06, fill=EMERALD)
    text(s, 0.84, 3.48, 5.45, 0.24, "VALIDASI BERTAHAP & AMAN BAGI PELANGGAN", size=8.5, color=EMERALD, bold=True, spacing=70)
    stages = [
        ("Tahap 1 · Replay Offline", "Semua skenario (A–E) dijalankan pada rekaman identik → selisih murni dari aturan keputusan.", EMERALD),
        ("Tahap 2 · Mode Bayangan + Uji Terkendali", "Berjalan serentak read-only tanpa mengubah router; injeksi tc/netem di jam sepi pada PCC & Linux nftables.", STEEL),
        ("Tahap 3 · Produksi Aktif Berjenjang", "Aktifkan penulisan mangle terbatas dengan saklar rollback seketika ke 1:1:1 + stratifikasi cuaca & headroom.", CRIMSON),
    ]
    sy = 3.78
    for stt, sdd, scc in stages:
        rect(s, 0.84, sy, 5.46, 0.84, fill=MIST, radius=0.06)
        rect(s, 0.84, sy, 0.06, 0.84, fill=scc)
        text(s, 1.00, sy + 0.08, 5.20, 0.22, stt, size=8.8, color=scc, bold=True)
        text(s, 1.00, sy + 0.32, 5.20, 0.46, sdd, size=8.1, color=SLATE, ls=1.14)
        sy += 0.94

    rect(s, 6.80, 3.32, 5.91, 3.36, fill=WHITE, line=BORDER, radius=0.05)
    rect(s, 6.80, 3.32, 5.91, 0.06, fill=GOLD)
    text(s, 7.02, 3.48, 5.45, 0.24, "JADWAL PENELITIAN 3 BULAN · NDLC (TABEL 1)", size=8.5, color=GOLD, bold=True, spacing=70)
    rect(s, 7.02, 3.78, 5.46, 0.28, fill=OBSIDIAN)
    text(s, 7.12, 3.82, 2.95, 0.20, "Tahapan NDLC", size=7.8, color=WHITE, bold=True)
    for ml, mx in (("Bln 1", 10.16), ("Bln 2", 10.92), ("Bln 3", 11.68)):
        text(s, mx, 3.82, 0.72, 0.20, ml, size=7.8, color=WHITE, bold=True, align=PP_ALIGN.CENTER)

    sched = [
        ("1. Analysis & Baseline", (1, 0, 0), CRIMSON),
        ("2. Design Model & Ambang", (1, 0, 0), CRIMSON),
        ("3. Simulation Prototyping", (1, 1, 0), STEEL),
        ("4. Implementation Bertahap", (0, 1, 0), STEEL),
        ("5. Monitoring (E, U, F, QoS)", (0, 1, 1), EMERALD),
        ("6. Management & Tesis", (0, 0, 1), GOLD),
    ]
    gy = 4.10
    for idx_r, (slbl, bars, bcol) in enumerate(sched):
        rect(s, 7.02, gy, 5.46, 0.39, fill=(WHITE if idx_r % 2 == 0 else MIST), line=BORDER, line_w=0.5)
        text(s, 7.12, gy + 0.08, 2.95, 0.22, slbl, size=8.2, color=OBSIDIAN, bold=True)
        for bi, on in enumerate(bars):
            bx = 10.20 + bi * 0.76
            if on:
                rect(s, bx, gy + 0.07, 0.62, 0.24, fill=bcol, radius=0.30)
                text(s, bx, gy + 0.08, 0.62, 0.20, "✓", size=8.4, color=WHITE, bold=True, align=PP_ALIGN.CENTER)
            else:
                rect(s, bx, gy + 0.07, 0.62, 0.24, fill=IVORY, line=BORDER, radius=0.30)
        gy += 0.40


# ---------------------------------------------------------------------------
# Slide 17 — [BARU] Antisipasi Pertanyaan Kunci Penguji & Garis Pertahanan
# ---------------------------------------------------------------------------
def slide_17_qa_defense(prs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    chrome(s, "16 · Antisipasi Diskusi & Tanya Jawab",
           "Enam pertanyaan kritis penguji dan garis pertahanan ilmiahnya",
           "Disarikan dari peta tanya-jawab proposal: satu kalimat tesis dulu, tunjuk subbab, bedakan klaim vs adopsi, akui batas.", 17)

    qas = [
        ("Q1 · «Semua komponennya lama, ini cuma integrasi?»",
         "Betul, ini gap integrasi — bukan klaim CUSUM/PCC baru. Yang diklaim adalah titik sambungnya: dapat diturunkan (h*), diukur (E/U/F), dan direplikasi (Subbab 1.2.10).",
         CRIMSON),
        ("Q2 · «Apakah q₀ diperbarui di loop lambat?»",
         "TIDAK. q₀ hanya diperbarui melalui kalibrasi berlabel terpisah. Loop lambat (2 menit) hanya memperbarui λ, L, H, dan pasangan ambang h↓/h↑ (Subbab 2.5.6).",
         STEEL),
        ("Q3 · «Bukankah ini cuma memindahkan kerugian dari E ke U?»",
         "Justru itu alasan ambang harus adaptif: faktor β(H) mengecilkan asimetri saat headroom sempit. H1 menguji penurunan E pada tingkat U yang setara (Subbab 1.4).",
         EMERALD),
        ("Q4 · «Ambang adaptif bisa mengejar noise sesaat?»",
         "Dicegah oleh pemisahan dua skala waktu: deteksi di loop cepat (6 s) memakai CUSUM bermemori, sedangkan ambang baru dihitung ulang setiap 2 menit (Subbab 2.5.6).",
         GOLD),
        ("Q5 · «Hanya satu situs, bagaimana generalisasinya?»",
         "Generalisasi lintas kota tidak diklaim (Subbab 1.7). Kontribusi adalah mekanisme & kelayakan pada 1 situs, diperkuat netralitas aktuator Linux nftables.",
         CRIMSON),
        ("Q6 · «Bagaimana jika semua jalur terdegradasi serentak?»",
         "Aturan 3 peta aksi: pertahankan rasio nominal 1:1:1 karena tidak ada jalur sehat tujuan evakuasi. Memaksa perpindahan hanya menambah gangguan (Subbab 2.5.5).",
         STEEL),
    ]

    coords = [
        (MX, 1.50), (6.79, 1.50),
        (MX, 3.24), (6.79, 3.24),
        (MX, 4.98), (6.79, 4.98),
    ]
    for (q, a, col), (x, y) in zip(qas, coords):
        rect(s, x, y, 5.92, 1.58, fill=WHITE, line=BORDER, radius=0.05)
        rect(s, x, y, 0.08, 1.58, fill=col)
        text(s, x + 0.22, y + 0.12, 5.52, 0.30, q, size=9.2, color=col, bold=True)
        text(s, x + 0.22, y + 0.48, 5.52, 1.00, a, size=8.4, color=OBSIDIAN, ls=1.18)


# ---------------------------------------------------------------------------
# Slide 18 — Penutup & Kalimat Klaim Utama
# ---------------------------------------------------------------------------
def slide_18_closing(prs, close_path):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    s.shapes.add_picture(close_path, 0, 0, width=Inches(SW), height=Inches(SH))
    rect(s, 0, 0, 0.16, SH, fill=GOLD)

    text(s, 0.86, 0.64, 6.0, 0.24, "RINGKASAN & PENUTUP", size=9.2, color=GOLD_LIGHT, bold=True, spacing=160)
    text(s, 0.86, 0.96, 9.8, 0.54, "Ringkasan konsep, letak kontribusi, & rencana bukti",
         size=25.0, color=WHITE, bold=True)
    rect(s, 0.86, 1.56, 1.50, 0.045, fill=GOLD)

    rect(s, 0.86, 1.80, 10.20, 1.04, fill="2A1A1D", line=GOLD, radius=0.06, line_w=1.0)
    text(s, 1.06, 1.90, 9.80, 0.22, "KALIMAT KLAIM UTAMA PENELITIAN", size=8.0, color=GOLD_LIGHT, bold=True, spacing=100)
    text(s, 1.06, 2.16, 9.80, 0.62,
         "«Penelitian ini menurunkan besar asimetri ambang histeresis dari konsekuensi keputusan per-koneksi dan headroom kapasitas, "
         "lalu menerjemahkannya ke rasio hash sadar-SRLG dengan perubahan pemetaan minimal (bukan mengklaim CUSUM atau PCC sebagai temuan baru).»",
         size=9.6, color=WHITE, italic=True, ls=1.18)

    items = [
        ("01 · KONSEP", "Komitmen per-koneksi menjelaskan MENGAPA ambang harus asimetris; headroom menjelaskan SEBERAPA asimetris pada saat itu."),
        ("02 · BUKTI AWAL", "Pengamatan 106 jam (896.721 probe) pada FO, Starlink A, & B membuktikan SRLG dan reduksi perubahan status hingga 84,5%."),
        ("03 · KEJUJURAN BATAS", "Satu situs RT/RW Net (belum generalisasi enterprise), tanpa migrasi sesi aktif, serta validasi ablasi & nftables pada tahap pengujian."),
    ]
    ty = 3.06
    for tag, desc in items:
        badge(s, 0.86, ty, 2.05, 0.30, tag, fill=CRIMSON, fg=GOLD_LIGHT, size=8.2)
        text(s, 3.08, ty + 0.01, 8.90, 0.52, desc, size=10.0, color="E6EDF3", ls=1.16)
        ty += 0.70

    rect(s, 0.86, 5.30, 11.6, 0.015, fill="4A3B3D")
    text(s, 0.86, 5.48, 7.8, 0.44, "Terima Kasih · Mohon Masukan & Arahan", size=21.5, color=WHITE, bold=True)
    text(s, 0.86, 6.00, 8.4, 0.56,
         "Kasmil Papalia (D082252011) · Pembimbing I: Dr. Eng. Ady Wahyudi Paundu, S.T., M.T.\n"
         "Program Studi Magister Teknik Informatika · Fakultas Teknik · Universitas Hasanuddin",
         size=9.3, color="C9B8BA", ls=1.22)

    logo_p = os.path.join(ASSETS, "logo_unhas.png")
    rect(s, 11.42, 0.66, 1.12, 1.30, fill=WHITE, radius=0.10)
    s.shapes.add_picture(logo_p, Inches(11.54), Inches(0.76), height=Inches(1.10))
    badge(s, 9.64, 5.72, 2.86, 0.38, "Sesi Diskusi & Tanya Jawab", fill=CRIMSON, fg=WHITE, size=9.2)


def main():
    panel_path = os.path.join(ASSETS, "cover_panel.png")
    close_path = os.path.join(ASSETS, "closing_bg.png")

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
    slide_08_architecture_layers(prs)
    slide_09_data_collector_replay(prs)
    slide_10_cusum_mechanism(prs)
    slide_11_core_concept(prs)
    slide_12_formulation_metrics(prs)
    slide_13_starlink_a_106h(prs)
    slide_14_three_links(prs)
    slide_15_preresearch_synthesis(prs)
    slide_16_evaluation_ndlc(prs)
    slide_17_qa_defense(prs)
    slide_18_closing(prs, close_path)

    prs.save(OUT)
    print(f"SUCCESS -> {OUT} ({len(prs.slides)} slides)")


if __name__ == "__main__":
    main()
