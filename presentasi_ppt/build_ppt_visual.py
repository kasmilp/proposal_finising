# -*- coding: utf-8 -*-
"""Generator PPT Seminar Proposal Tesis S2 — Edisi Visual Storytelling Akademik (13 Slide).

Dibangun 100% baru (narasi & visual terpisah total dari PPT sebelumnya):
  - Komposisi 80% visualisasi teknis (diagram arsitektur, ikon jaringan, flowchart,
    grafik time-series, matriks SOTA) dan 20% teks ringkas terarah.
  - Latar belakang putih akademik modern (#FFFFFF), 16:9 widescreen.
  - Kode warna semantik konsisten di seluruh slide:
      Hijau  (#16A34A) : Jalur sehat / kondisi normal
      Merah  (#DC2626) : Degradasi / jalur buruk
      Oranye (#EA580C) : Transisi / peringatan / zona penyangga
      Biru   (#1D4ED8) : Proses kontrol / keputusan / monitoring
  - 100% sinkron dengan `proposal_baru.docx` terbaru (Rumusan 1.3 packet loss & RTT,
    Hipotesis 1.4 H1–H2 tanpa H0, 3 Tujuan 1.5, 7 Batasan 1.7, Persamaan (1)–(10),
    Tabel 5, 6, 10, 11).
  - Dilengkapi sitasi ilmiah dan Speaker Notes panduan "tunjuk gambar & jelaskan"
    pada seluruh 13 slide.

Run:  .venv\\Scripts\\python.exe presentasi_ppt/build_ppt_visual.py
Out:  presentasi_ppt/Presentasi_Visual_Storytelling_Sempro_2026.pptx
"""
import os
import sys

from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

BASE = os.path.dirname(os.path.abspath(__file__))
if BASE not in sys.path:
    sys.path.insert(0, BASE)
import gen_visual_assets  # noqa: E402

ASSETS = os.path.join(BASE, "assets_visual")
OUT = os.path.join(BASE, "Presentasi_Visual_Storytelling_Sempro_2026.pptx")

# Palet Semantik Modern Akademik (Latar Putih)
WHITE = "FFFFFF"
BG_SOFT = "F8FAFC"
BORDER = "E2E8F0"
INK = "0F172A"
SLATE = "475569"
MUTED = "64748B"

GREEN = "16A34A"
GREEN_DARK = "15803D"
GREEN_PALE = "DCFCE7"

RED = "DC2626"
RED_DARK = "B91C1C"
RED_PALE = "FEE2E2"

ORANGE = "EA580C"
ORANGE_DARK = "C2410C"
ORANGE_PALE = "FFEDD5"

BLUE = "1D4ED8"
BLUE_DARK = "1E40AF"
BLUE_PALE = "DBEAFE"

FONT = "Segoe UI"
MONO = "Consolas"

SW, SH = 13.333, 7.5
MX = 0.52
TOTAL = 13


def rgb(hx):
    return RGBColor.from_string(hx)


def set_bg(slide, color=WHITE):
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = rgb(color)


def rect(slide, x, y, w, h, fill=WHITE, line=None, radius=0.0, line_w=0.9):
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


def text(slide, x, y, w, h, s, size=10.5, color=INK, bold=False, italic=False,
         font=FONT, align=PP_ALIGN.LEFT, valign=MSO_ANCHOR.TOP, ls=1.14, spacing=None):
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


def badge(slide, x, y, w, h, label, fill=BLUE_PALE, fg=BLUE_DARK, size=8.0, line=None):
    shp = rect(slide, x, y, w, h, fill=fill, line=line, radius=0.45, line_w=0.8)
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


def fit_img(slide, path, x, y, max_w, max_h):
    with Image.open(path) as im:
        iw, ih = im.size
    ratio = iw / float(ih)
    w, h = max_w, max_w / ratio
    if h > max_h:
        h, w = max_h, max_h * ratio
    cx = x + (max_w - w) / 2.0
    cy = y + (max_h - h) / 2.0
    slide.shapes.add_picture(path, Inches(cx), Inches(cy), width=Inches(w), height=Inches(h))
    return cx, cy, w, h


def add_legend_footer(slide, num, citation):
    """Footer tipis: garis pemisah, sitasi ilmiah di kiri, legenda warna semantik di kanan."""
    rect(slide, MX, 7.06, SW - 2 * MX, 0.012, fill=BORDER)
    text(slide, MX, 7.12, 8.10, 0.28, f"Sitasi: {citation}" if citation else "Seminar Proposal Tesis S2 · Teknik Informatika · Universitas Hasanuddin",
         size=7.4, color=MUTED, italic=bool(citation))

    # Legenda warna semantik 4 titik
    lx = 8.78
    for col, lbl, lw in [(GREEN, "Sehat", 0.72), (RED, "Degradasi", 0.96), (ORANGE, "Transisi", 0.86), (BLUE, "Kontrol", 0.80)]:
        rect(slide, lx, 7.18, 0.12, 0.12, fill=col, radius=0.5)
        text(slide, lx + 0.16, 7.12, lw, 0.24, lbl, size=7.3, color=SLATE, bold=True)
        lx += lw + 0.24

    text(slide, SW - MX - 0.65, 7.12, 0.65, 0.24, f"{num:02d}/{TOTAL:02d}",
         size=7.8, color=BLUE_DARK, bold=True, font=MONO, align=PP_ALIGN.RIGHT)


def chrome(slide, section, sec_col, sec_bg, title, cue, num, citation):
    set_bg(slide, WHITE)
    # Progress bar atas (Biru Kontrol)
    rect(slide, 0, 0, SW, 0.055, fill=BORDER)
    rect(slide, 0, 0, SW * (num / float(TOTAL)), 0.055, fill=BLUE)

    badge(slide, MX, 0.16, 2.48, 0.25, section.upper(), fill=sec_bg, fg=sec_col, size=7.5, line=sec_col)
    text(slide, MX + 2.62, 0.16, 9.6, 0.25, cue, size=8.8, color=SLATE, valign=MSO_ANCHOR.MIDDLE)
    text(slide, MX, 0.46, 12.25, 0.44, title, size=19.5, color=INK, bold=True, ls=1.02)
    rect(slide, MX, 0.96, SW - 2 * MX, 0.015, fill=BORDER)

    add_legend_footer(slide, num, citation)


def add_takeaway_strip(slide, label, message, accent=BLUE, bg=BLUE_PALE):
    """Pita ringkasan 1 baris (bagian dari porsi 20% teks)."""
    y = 6.46
    rect(slide, MX, y, SW - 2 * MX, 0.50, fill=bg, line=accent, radius=0.08, line_w=0.9)
    rect(slide, MX, y, 0.09, 0.50, fill=accent)
    badge(slide, MX + 0.18, y + 0.12, 1.55, 0.26, label, fill=accent, fg=WHITE, size=7.4)
    text(slide, MX + 1.85, y + 0.07, SW - 2 * MX - 2.00, 0.36, message,
         size=9.2, color=INK, bold=True, valign=MSO_ANCHOR.MIDDLE, ls=1.12)


def add_notes(slide, note_text):
    slide.notes_slide.notes_text_frame.text = note_text


# ---------------------------------------------------------------------------
# SLIDE 01 — Sampul Visual (Latar Putih Modern + Diagram Hero)
# ---------------------------------------------------------------------------
def build_slide_01(prs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    set_bg(s, WHITE)
    rect(s, 0, 0, SW, 0.08, fill=BLUE)
    rect(s, 0, 0, 0.12, SH, fill=BLUE)

    badge(s, 0.62, 0.56, 3.15, 0.30, "SEMINAR PROPOSAL TESIS S2 · 2026", fill=BLUE_PALE, fg=BLUE_DARK, size=8.2, line=BLUE)

    text(s, 0.62, 1.04, 6.75, 2.35,
         "Pengembangan Histeresis\nAsimetris Sekuensial untuk\nPenyesuaian Rasio Dinamis\nMulti-WAN FO & Satelit LEO",
         size=26.5, color=INK, bold=True, ls=1.05)

    text(s, 0.62, 3.48, 6.65, 0.52,
         "Studi Kasus: Per-Connection Classifier (PCC) pada Router MikroTik",
         size=11.5, color=BLUE_DARK, bold=True)

    # Ringkasan 4 pilar visual
    rect(s, 0.62, 4.06, 6.55, 0.015, fill=BORDER)
    pillars = [
        ("1. Latar Belakang", "Topologi FO+2 LEO, PCC statis vs dinamis, bukti 106 jam", GREEN, GREEN_PALE),
        ("2. Tinjauan Pustaka", "Pemilihan CUSUM, 3 jenis histeresis, peta SOTA & gap", ORANGE, ORANGE_PALE),
        ("3. Rumusan & Hipotesis", "Loss & RTT, H1–H2, indikator E, U, F, & QoS", RED, RED_PALE),
        ("4. Novelty & Solusi", "Ambang adaptif headroom, 2 loop, SRLG, simulasi 3 fase", BLUE, BLUE_PALE),
    ]
    py = 4.22
    for pt, pd, pc, pbg in pillars:
        rect(s, 0.62, py, 0.10, 0.34, fill=pc)
        text(s, 0.82, py + 0.02, 1.95, 0.30, pt, size=8.6, color=INK, bold=True, valign=MSO_ANCHOR.MIDDLE)
        text(s, 2.80, py + 0.02, 4.45, 0.30, pd, size=8.4, color=SLATE, valign=MSO_ANCHOR.MIDDLE)
        py += 0.40

    # Identitas Penyusun & Pembimbing
    rect(s, 0.62, 5.92, 6.55, 0.015, fill=BORDER)
    text(s, 0.62, 6.04, 3.10, 0.20, "PENYUSUN", size=7.4, color=BLUE_DARK, bold=True, spacing=100)
    text(s, 0.62, 6.24, 3.10, 0.26, "Kasmil Papalia", size=12.0, color=INK, bold=True)
    text(s, 0.62, 6.52, 3.10, 0.22, "NIM D082252011", size=9.0, color=SLATE, font=MONO)

    text(s, 3.72, 6.04, 3.60, 0.20, "PEMBIMBING I", size=7.4, color=BLUE_DARK, bold=True, spacing=100)
    text(s, 3.72, 6.24, 3.60, 0.26, "Dr. Eng. Ady Wahyudi Paundu, S.T., M.T.", size=10.6, color=INK, bold=True)
    text(s, 3.72, 6.52, 3.60, 0.22, "Magister Teknik Informatika · FT Unhas", size=8.6, color=SLATE)

    text(s, 0.62, 7.04, 6.65, 0.24,
         "Program Studi Magister Teknik Informatika · Fakultas Teknik · Universitas Hasanuddin · Gowa",
         size=7.8, color=MUTED)

    # Kanan: Diagram Hero Arsitektur (100% baru)
    fit_img(s, os.path.join(ASSETS, "fig01_cover_hero.png"), 7.45, 0.45, 5.45, 6.65)

    add_notes(s,
        "SLIDE 1 — PEMBUKAAN (30 detik):\n"
        "• Salam dan perkenalkan judul tesis.\n"
        "• Tunjuk diagram kanan: 'Bapak/Ibu penguji, di sisi kanan terlihat gambaran utuh penelitian ini: jaringan multi-WAN "
        "dengan 1 jalur Fiber Optic dan 2 Starlink yang berbagi risiko (SRLG), dikelola router MikroTik PCC, dengan kontroler "
        "eksternal yang menyesuaikan rasio pembagian beban secara dinamis berdasarkan packet loss, RTT, dan headroom kapasitas.'\n"
        "• Jelaskan alur 4 bagian presentasi (Latar Belakang → Tinjauan Pustaka → Rumusan & Hipotesis → Novelty & Solusi).")


# ---------------------------------------------------------------------------
# SLIDE 02 — 1. Latar Belakang (a): Topologi Multi-WAN & Mekanisme PCC Statis
# ---------------------------------------------------------------------------
def build_slide_02(prs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    chrome(s, "1. Latar Belakang", GREEN_DARK, GREEN_PALE,
           "Topologi Multi-WAN Heterogen & Mekanisme Kerja PCC Statis",
           "Menunjukkan infrastruktur riil lokasi penelitian (1 FO + 2 Starlink) dan cara PCC memetakan koneksi via hash.",
           2, "Cao et al. (2000); Kumar & Golash (2009); Amalia et al. (2022); Cui et al. (2002)")

    fit_img(s, os.path.join(ASSETS, "fig02_topologi_pcc_statis.png"), MX, 1.08, SW - 2 * MX, 5.26)
    add_takeaway_strip(s, "INTI MASALAH",
                       "PCC menjaga urutan TCP lewat hash & NAT pinning, tetapi rasio statis 1:1:1 membuat koneksi baru tetap masuk ke jalur yang sedang rusak.",
                       accent=ORANGE, bg=ORANGE_PALE)

    add_notes(s,
        "SLIDE 2 — TOPOLOGI & CARA KERJA PCC STATIS (1,5 menit):\n"
        "• Tunjuk Panel A (kiri): Lokasi penelitian adalah RT/RW Net komersial di Desa Waeura, Kab. Buru, Maluku dengan 3 WAN: "
        "1 FO IndiHome (ether3-ISP-C, kapasitas puncak teramati 82 Mbps) dan 2 terminal Starlink Gen 4 (ether1-ISP-A, ether2-ISP-B) "
        "pada satu lokasi sehingga berbagi cuaca & konstelasi satelit (Shared Risk Link Group / SRLG).\n"
        "• Tunjuk Panel B (kanan): Jelaskan alur PCC statis langkah per langkah: koneksi baru → hash atribut (Src/Dst IP & Port) "
        "mod N=3 → masuk bucket 3/0 (FO), 3/1 (SL-A), atau 3/2 (SL-B) → keluar melalui gateway tetap.\n"
        "• Tunjuk kotak oranye di bawah: Tekankan NAT pinning (komitmen per-koneksi). Begitu koneksi masuk jalur buruk, ia tertambat "
        "di sana sampai sesi selesai — perubahan rasio hanya memengaruhi koneksi baru!")


# ---------------------------------------------------------------------------
# SLIDE 03 — 1. Latar Belakang (b): Normal vs Degradasi — PCC Statis vs Dinamis
# ---------------------------------------------------------------------------
def build_slide_03(prs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    chrome(s, "1. Latar Belakang", RED_DARK, RED_PALE,
           "Kondisi Normal vs Degradasi ISP: Perbandingan PCC Statis & Dinamis",
           "Ilustrasi dampak degradasi satu jalur Starlink pada PCC statis 1:1:1 dibandingkan penyesuaian rasio dinamis.",
           3, "Ma et al. (2023); Boeckenholt et al. (2024); Ullah et al. (2025); Duliades Mirsal & Herman Bedi Agtriadi (2026)")

    fit_img(s, os.path.join(ASSETS, "fig03_statis_vs_dinamis.png"), MX, 1.08, SW - 2 * MX, 5.26)
    add_takeaway_strip(s, "URGENSI DINAMIS",
                       "Saat Starlink A terdegradasi (hujan/transien), PCC dinamis mengevakuasi bucket SL-A ke FO sehat — menghindari SL-B yang berbagi risiko SRLG.",
                       accent=BLUE, bg=BLUE_PALE)

    add_notes(s,
        "SLIDE 3 — PERBANDINGAN PCC STATIS VS DINAMIS (1,5 menit):\n"
        "• Tekankan label 'ILUSTRASI SKENARIO' di kanan atas.\n"
        "• Tunjuk Panel 1 (Hijau): Saat ketiga jalur sehat, PCC 1:1:1 bekerja optimal membagi koneksi merata.\n"
        "• Tunjuk Panel 2 (Merah): Ketika Starlink A mengalami degradasi (rain fade tropis atau lonjakan latensi periodik 15 s), "
        "PCC statis tetap memaksa 1/3 koneksi baru melewati SL-A! Akibat NAT pinning, sekitar 33% sesi pelanggan mengalami lag/putus.\n"
        "• Tunjuk Panel 3 (Biru): Pada PCC dinamis yang diusulkan, kontroler mendeteksi degradasi lalu memindahkan porsi SL-A ke FO "
        "(menjadi FO 2/3, SL-B 1/3), bukan ke SL-B karena keduanya berbagi SRLG. Koneksi baru aman dan sesi lama tetap utuh.")


# ---------------------------------------------------------------------------
# SLIDE 04 — 1. Latar Belakang (c): Grafik Data Studi Pendahuluan (Empiris)
# ---------------------------------------------------------------------------
def build_slide_04(prs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    chrome(s, "1. Latar Belakang", ORANGE_DARK, ORANGE_PALE,
           "Bukti Empiris Studi Pendahuluan: Mengapa Asimetri Harus Adaptif",
           "Data nyata kolektor read-only di lokasi penelitian (5 sesi awal ~45 jam & kalibrasi 19 sesi ~106 jam, 13 Nov–3 Des 2026).",
           4, "Data Empiris Pra-Penelitian (Proposal Subbab 1.1, 1.2.8, 2.5.4, & Lampiran 2 Tabel 11)")

    fit_img(s, os.path.join(ASSETS, "fig04_data_pendahuluan.png"), MX, 1.08, SW - 2 * MX, 5.22)
    add_takeaway_strip(s, "TEMUAN KUNCI",
                       "Asimetri 4× menekan paparan E dari 6,62%→0,18% (13 Nov), tetapi asimetri tetap 8× menahan 21% kapasitas sehat di episode singkat (25 Nov) → butuh ambang adaptif!",
                       accent=RED, bg=RED_PALE)

    add_notes(s,
        "SLIDE 4 — BUKTI DATA STUDI PENDAHULUAN (2 menit — SLIDE PENGUAT URGENSI):\n"
        "• Ini 100% DATA EMPIRIS lapangan, bukan ilustrasi.\n"
        "• Tunjuk Grafik A: Puncak beban malam 25 Nov mencapai 174 Mbps (rerata 110 Mbps), jauh melampaui puncak FO (82 Mbps) — "
        "artinya FO saja tidak sanggup menampung seluruh beban, dan FO juga pernah menyumbang 57% siklus buruk (17–18 Nov). "
        "Selain itu, peluang SL-B ikut buruk saat SL-A buruk mencapai 0,57–0,78 (gabungan 0,64 = 86× peluang dasar → bukti SRLG!).\n"
        "• Tunjuk Grafik B (13 Nov): Pada degradasi nyata, PCC statis memaparkan 6,62% beban ke jalur buruk; k-berturut 6,24% (55 transisi/jam); "
        "CUSUM simetris 1,53% (16,9/jam); CUSUM asimetris 4× turun drastis ke 0,18% dengan hanya 1,6 transisi/jam! "
        "(Pada 19 sesi/106 jam Tabel 11: SL-A turun dari 387 → 79 → 60 perubahan status.)\n"
        "• Tunjuk Grafik C (25 Nov): Pada episode singkat (median ±4 s), memaksa asimetri tetap 8× hanya sedikit menurunkan E (1,71%→1,52%) "
        "tetapi menahan 21% kapasitas sehat (U)! Kesimpulan: besar asimetri TIDAK boleh ditetapkan sekali, harus adaptif!")


# ---------------------------------------------------------------------------
# SLIDE 05 — 2. Tinjauan Pustaka (a): Perbandingan Metode & Alasan CUSUM Dua Arah
# ---------------------------------------------------------------------------
def build_slide_05(prs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    chrome(s, "2. Tinjauan Pustaka", BLUE_DARK, BLUE_PALE,
           "Perbandingan Metode Terdahulu & Alasan Memilih CUSUM Dua Arah",
           "Visualisasi mekanisme empat pendekatan deteksi/seleksi jalur dan gerbang keputusan pemilihan metode (Subbab 1.2.6).",
           5, "Page (1954); Lorden (1971); Moustakides (1986); Wang & Kuo (2013); Boeckenholt et al. (2024); Troia et al. (2025); Ali et al. (2025)")

    fit_img(s, os.path.join(ASSETS, "fig05_perbandingan_metode.png"), MX, 1.08, SW - 2 * MX, 5.26)
    add_takeaway_strip(s, "ALASAN CUSUM",
                       "CUSUM dua arah optimal secara minimaks (Lorden–Moustakides), menimbang kekuatan bukti LLR, ringan di loop cepat, dan ambangnya dapat diturunkan dari konsekuensi.",
                       accent=GREEN, bg=GREEN_PALE)

    add_notes(s,
        "SLIDE 5 — PERBANDINGAN METODE & PEMILIHAN CUSUM (1,5 menit):\n"
        "• Tunjuk 4 kartu atas dari kiri ke kanan:\n"
        "  1) SAW/AHP/TOPSIS (Wang & Kuo, 2013): menilai kondisi sesaat tanpa memori lintas waktu → grafik merah bergetar (flapping).\n"
        "  2) ML/ANN (Boeckenholt 2024; Ali 2025): butuh data berlabel besar & komputasi berat, daya prediksi fluktuasi Starlink terbatas.\n"
        "  3) Failover k-sampel & timer SD-WAN (Fu 2024; Troia 2025): menghitung kejadian sama rata tanpa menimbang seberapa kuat bukti.\n"
        "  4) CUSUM Dua Arah (Page 1954; Lorden 1971): mengakumulasi bobot LLR dengan kendali matematis ARL vs tunda deteksi.\n"
        "• Tunjuk flowchart biru di bawah: Ikuti 3 pertanyaan penyaring yang mengerucut ke CUSUM Dua Arah + Ambang Adaptif.")


# ---------------------------------------------------------------------------
# SLIDE 06 — 2. Tinjauan Pustaka (b): Histeresis Simetris, Asimetris, & Adaptif
# ---------------------------------------------------------------------------
def build_slide_06(prs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    chrome(s, "2. Tinjauan Pustaka", ORANGE_DARK, ORANGE_PALE,
           "Evolusi Histeresis: Simetris, Asimetris Tetap, vs Ambang Adaptif",
           "Ilustrasi perbedaan respons tiga rezim histeresis saat menghadapi pemulihan semu dan penyempitan kapasitas jam sibuk.",
           6, "Alhabo & Zhang (2018); Demir et al. (2022); Juan et al. (2022); Tournaire et al. (2023); Natarajan et al. (2009)")

    fit_img(s, os.path.join(ASSETS, "fig06_tiga_histeresis.png"), MX, 1.08, SW - 2 * MX, 5.26)
    add_takeaway_strip(s, "PERBEDAAN INTI",
                       "Simetris tertipu pulih semu; Asimetris tetap menahan kapasitas saat sibuk; Ambang adaptif otomatis menyusutkan asimetri ketika headroom menipis.",
                       accent=BLUE, bg=BLUE_PALE)

    add_notes(s,
        "SLIDE 6 — TIGA REZIM HISTERESIS (1,5 menit):\n"
        "• Tekankan label 'ILUSTRASI' di sudut kanan atas.\n"
        "• Tunjuk Panel 1 (Simetris): Ketika jalur sempat normal 2 siklus di antara degradasi (zona oranye 'Semu'), aturan simetris "
        "tertipu dan langsung memulihkan jalur — padahal jalur kambuh lagi! Ini menimbulkan osilasi dan menambatkan koneksi baru ke jalur rusak.\n"
        "• Tunjuk Panel 2 (Asimetris Tetap, mis. h↑ = 4·h↓): Berhasil menolak pemulihan semu, TETAPI saat masuk zona biru 'JAM SIBUK' "
        "ketika kapasitas langka, aturan tetap ini terlalu lambat memulihkan jalur sehingga kapasitas sehat tertahan percuma (U tinggi).\n"
        "• Tunjuk Panel 3 (Ambang Adaptif Usulan): Saat headroom longgar (kiri), berperilaku sangat hati-hati seperti asimetris lebar; "
        "saat masuk jam sibuk (kanan), ambang pemulihan turun otomatis sehingga jalur pulih lebih cepat tanpa osilasi!")


# ---------------------------------------------------------------------------
# SLIDE 07 — 2. Tinjauan Pustaka (c): State of the Art & Research Gap
# ---------------------------------------------------------------------------
def build_slide_07(prs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    chrome(s, "2. Tinjauan Pustaka", BLUE_DARK, BLUE_PALE,
           "State of the Art & Pemetaan Kesenjangan Penelitian (Research Gap)",
           "Sintesis 19 publikasi kunci pada Lampiran 1 (Tabel 10) terhadap lima dimensi arsitektur pembagian beban multi-WAN.",
           7, "Lampiran 1 Tabel 10: Page (1954) s.d. Garcia (2025), Troia (2025), Ali (2025), Duliades Mirsal & Herman Bedi Agtriadi (2026)")

    fit_img(s, os.path.join(ASSETS, "fig07_sota_gap.png"), MX, 1.08, SW - 2 * MX, 5.26)
    add_takeaway_strip(s, "RESEARCH GAP",
                       "Belum ditemukan studi yang menurunkan asimetri ambang CUSUM dua arah dari komitmen per-koneksi + headroom pada multi-WAN hash sadar-SRLG.",
                       accent=GREEN, bg=GREEN_PALE)

    add_notes(s,
        "SLIDE 7 — STATE OF THE ART & RESEARCH GAP (1,5 menit):\n"
        "• Tunjuk matriks kiri: Kami mengelompokkan 19 penelitian utama (Tabel 10) ke 7 klaster. Kelompok CUSUM (baris 1–2) kuat di "
        "deteksi sekuensial tapi tidak membahas pembagian beban multi-WAN; kelompok handover/cloud (baris 3) memakai ambang ganda tetapi "
        "bukan dari komitmen per-koneksi; kelompok PCC/SD-WAN/multihoming (baris 4–6) masih rasio statis atau ambang heuristik.\n"
        "• Tunjuk kuadran kanan atas (hijau): Posisi tesis ini tepat mengisi ruang kosong yang menghubungkan deteksi sekuensial (sumbu X) "
        "dengan kesadaran komitmen per-koneksi, headroom, SRLG, dan minimal-remap (sumbu Y).")


# ---------------------------------------------------------------------------
# SLIDE 08 — 3. Rumusan Masalah, Hipotesis (H1–H2), & Indikator Evaluasi
# ---------------------------------------------------------------------------
def build_slide_08(prs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    chrome(s, "3. Rumusan & Hipotesis", RED_DARK, RED_PALE,
           "Rumusan Masalah, Hipotesis (H1–H2), & Indikator Evaluasi",
           "Menghubungkan permasalahan packet loss & RTT (Subbab 1.3) dengan hipotesis (1.4) serta metrik uji (Tabel 7 & 9).",
           8, "Proposal Subbab 1.3, 1.4, 1.5, 2.6.1 (Tabel 7), & 2.7.3 (Tabel 9)")

    # Atas Kiri: Kotak Rumusan Masalah (1.3 — verbatim)
    rect(s, MX, 1.06, 5.55, 1.48, fill=RED_PALE, line=RED, radius=0.06, line_w=1.2)
    badge(s, MX + 0.14, 1.15, 2.35, 0.24, "RUMUSAN MASALAH (1.3)", fill=RED, fg=WHITE, size=7.4)
    text(s, MX + 0.14, 1.46, 5.28, 0.98,
         "Bagaimana meningkatkan keandalan koneksi jaringan multi-WAN ketika terjadi degradasi kualitas jalur ISP berdasarkan parameter packet loss dan RTT?",
         size=10.3, color=INK, bold=True, ls=1.22)

    # Atas Kanan: Kotak Hipotesis H1 & H2 (1.4 — verbatim Opsi B tanpa H0)
    hx = MX + 5.75
    hw = SW - 2 * MX - 5.75
    rect(s, hx, 1.06, hw, 1.48, fill=BLUE_PALE, line=BLUE, radius=0.06, line_w=1.2)
    badge(s, hx + 0.14, 1.15, 2.25, 0.24, "HIPOTESIS PENELITIAN (1.4)", fill=BLUE, fg=WHITE, size=7.4)
    text(s, hx + 0.14, 1.44, hw - 0.28, 0.56,
         "H1: Ambang adaptif berbasis kondisi operasional menurunkan paparan koneksi pada jalur terdegradasi (E) dan frekuensi rekonfigurasi (F) dibandingkan histeresis k-sampel-berturut dan CUSUM simetris pada kapasitas tertahan (U) yang setara.",
         size=8.1, color=INK, ls=1.14)
    text(s, hx + 0.14, 2.04, hw - 0.28, 0.44,
         "H2: Sistem yang diusulkan menurunkan paparan E serta memperbaiki QoS sisi klien dibandingkan PCC statis saat terjadi degradasi jalur.",
         size=8.1, color=BLUE_DARK, bold=True, ls=1.14)

    # Bawah (Visual Dominan): Hubungan Masalah -> Metode -> Hasil + 4 Kartu Indikator (E, U, F, QoS)
    fit_img(s, os.path.join(ASSETS, "fig08_kerangka_indikator.png"), MX, 2.66, SW - 2 * MX, 4.30)

    add_notes(s,
        "SLIDE 8 — RUMUSAN MASALAH, HIPOTESIS, & INDIKATOR (1,5 menit):\n"
        "• Bacakan singkat Rumusan Masalah (kotak merah kiri atas) — fokus tepat pada packet loss dan RTT.\n"
        "• Tunjuk kotak biru kanan atas (H1 & H2): H1 menguji keunggulan mekanisme ambang adaptif vs metode dinamis pembanding "
        "(k-sampel-berturut & CUSUM simetris); H2 menguji perbaikan nyata terhadap baseline PCC statis 1:1:1.\n"
        "• Tunjuk diagram alur tengah (Merah → Biru → Hijau): menunjukkan benang merah langsung dari masalah ke 3 tujuan khusus dan H1–H2.\n"
        "• Tunjuk 4 kartu indikator bawah: E (paparan serendah mungkin), U (kapasitas tertahan terkendali/setara saat dibanding), "
        "F (frekuensi remap rendah agar stabil), dan QoS klien (delay, jitter, packet loss turun; throughput naik; diuji α = 0,05).")


# ---------------------------------------------------------------------------
# SLIDE 09 — 4. Novelty & Arsitektur Sistem Keseluruhan
# ---------------------------------------------------------------------------
def build_slide_09(prs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    chrome(s, "4. Novelty & Arsitektur", BLUE_DARK, BLUE_PALE,
           "Kebaruan Penelitian & Arsitektur Sistem Keseluruhan",
           "Pemisahan data plane router (aktuator PCC) dari kontroler eksternal via API-SSL, monitoring, basis data, dan pembanding.",
           9, "Ali et al. (2025); Cui et al. (2002); Proposal Subbab 1.2.10, 2.4 (Tabel 2–3), & 2.5.1–2.5.2")

    fit_img(s, os.path.join(ASSETS, "fig09_novelty_arsitektur.png"), MX, 1.06, SW - 2 * MX, 5.32)
    add_takeaway_strip(s, "DESAIN ARSITEKTUR",
                       "Komputasi deteksi & optimasi ambang berjalan di luar router (Server Controller via API-SSL) sehingga CPU router tetap ringan & aman.",
                       accent=BLUE, bg=BLUE_PALE)

    add_notes(s,
        "SLIDE 9 — KEBARUAN & ARSITEKTUR SISTEM (2 menit):\n"
        "• Tunjuk strip atas (Oranye → Hijau): Bandingkan batas riset terdahulu dengan 3 titik sambung kebaruan kita "
        "(penurunan ambang analitis dari komitmen NAT + headroom, integrasi CUSUM 2 arah → peta aksi SRLG → kuantisasi minimal-remap).\n"
        "• Tunjuk diagram arsitektur bawah dari kiri ke kanan:\n"
        "  1) 3 jalur WAN (1 FO hijau, 2 Starlink SRLG merah/oranye) masuk ke Router MikroTik RB1100AHx4 sebagai Data Plane.\n"
        "  2) Kanal biru API-SSL (port manajemen) menghubungkan router ke Server Controller (Ubuntu + Python 3.11): "
        "arah masuk membaca /ping, stok koneksi K, dan trafik B; arah keluar menulis remap bucket PCC.\n"
        "  3) Di dalam kontroler: modul Monitoring /ping (1.1.1.1 & 8.8.8.8 tiap 6 s) → Basis Data JSONL (probe, CUSUM, NAT) → "
        "Mesin Keputusan (CUSUM + Ambang Adaptif) → Peta Aksi SRLG & Minimal Remap.\n"
        "  4) Garis putus bawah: segmen uji tc/netem dan aktuator pembanding Linux nftables (mode bayangan).")


# ---------------------------------------------------------------------------
# SLIDE 10 — 4. Aliran Data (Loss & RTT → PCC) & Mekanisme CUSUM Dua Arah
# ---------------------------------------------------------------------------
def build_slide_10(prs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    chrome(s, "4. Solusi · Deteksi", BLUE_DARK, BLUE_PALE,
           "Aliran Data (Packet Loss & RTT → PCC) & Mekanisme CUSUM Dua Arah",
           "Transformasi /ping mentah menjadi skor bukti LLR dua nilai (Pers. 1–5) dan bukti asimetri informasi bawaan (Tabel 6).",
           10, "Page (1954); Lorden (1971); Xie et al. (2021); Proposal Subbab 2.5.3 Persamaan (1)–(5) & Tabel 5–6")

    fit_img(s, os.path.join(ASSETS, "fig10_aliran_cusum.png"), MX, 1.06, SW - 2 * MX, 5.32)
    add_takeaway_strip(s, "ASIMETRI INFORMASI",
                       "Satu sampel buruk '11' bernilai +3,63 nat (12,6× lebih kuat dari sampel normal −0,288 nat) → cepat evakuasi, 1 kambuh langsung gagalkan pulih semu!",
                       accent=GREEN, bg=GREEN_PALE)

    add_notes(s,
        "SLIDE 10 — ALIRAN DATA & MEKANISME CUSUM DUA ARAH (2 menit):\n"
        "• Tunjuk flowchart 6 langkah di atas (kiri → kanan): /ping 2 target per WAN tiap 6 s → Binerisasi Pers.(1) buruk jika loss "
        "atau RTT > median_900s + 30 ms → Pola y_k ∈ {00, 10, 01, 11} (gangguan 1 target saja seperti '10' diabaikan) → "
        "Skor LLR dua nilai Pers.(2)–(3) → Akumulasi CUSUM 2 arah S↓ & S↑ Pers.(4) → Remap PCC minimal Pers.(10).\n"
        "• Tunjuk grafik kiri bawah (label ILUSTRASI memakai parameter nyata SL-A): "
        "k=2 ('10') diabaikan; k=4–5 ('11') menaikkan S↓ tajam menembus h↓* → evakuasi lalu reset! "
        "Di k=7–8 saat jalur sesaat baik, S↑ baru merangkak kecil, lalu satu sampel kambuh di k=9 langsung mereset S↑ balik ke 0!\n"
        "• Tunjuk grafik kanan bawah (DATA EMPIRIS Tabel 6, 19 sesi): Bahkan dengan ambang simetris h=12, tunda pemulihan "
        "secara alami 2,7×–6,6× lebih lama dari tunda evakuasi (SL-A: 101 s vs 276 s; FO: 38 s vs 251 s).")


# ---------------------------------------------------------------------------
# SLIDE 11 — 4. Penentuan Ambang Adaptif & Diagram Loop Cepat–Loop Lambat
# ---------------------------------------------------------------------------
def build_slide_11(prs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    chrome(s, "4. Solusi · Inti Novelty", ORANGE_DARK, ORANGE_PALE,
           "Penentuan Ambang Adaptif Berbasis Headroom & Arsitektur Dua Loop",
           "Komitmen per-koneksi (L = K/λ) dan headroom H(t) → β(H) mengatur h↓* dan h↑* otomatis pada Loop Lambat (Pers. 6–9).",
           11, "Lorden (1971); Little (1961); Proposal Subbab 2.5.4 & 2.5.6 Persamaan (6)–(9)")

    fit_img(s, os.path.join(ASSETS, "fig11_ambang_dualoop.png"), MX, 1.06, SW - 2 * MX, 5.32)
    add_takeaway_strip(s, "INTI NOVELTY",
                       "β(H) berada di pembilang h↓* sekaligus penyebut h↑*: saat headroom turun 75%→10%, h↓* naik dan h↑* turun → asimetri menyusut otomatis (1,81×→1,19×)!",
                       accent=ORANGE, bg=ORANGE_PALE)

    add_notes(s,
        "SLIDE 11 — INTI NOVELTY: AMBANG ADAPTIF & DUA LOOP (2 menit — SLIDE PALING PENTING):\n"
        "• Tunjuk Grafik A di kiri (ILUSTRASI kalibrasi SL-A): Sumbu X adalah Headroom H(t) (fraksi kapasitas jalur sehat tersisa). "
        "Kurva hijau adalah ambang pemulihan h↑* (Pers. 9), kurva merah ambang evakuasi h↓* (Pers. 8). "
        "Karena bobot kelangkaan β(H) = β₀/(H+ε_H) ada di PEMBILANG h↓* dan di PENYEBUT h↑*: "
        "saat Jam Normal (H=75%), asimetri lebar (1,81× — cepat evakuasi, sangat hati-hati pulih); "
        "saat Jam Sibuk (H=10%), β(H) melonjak sehingga h↓* naik dan h↑* turun — rasio asimetri menyusut otomatis ke 1,19×!\n"
        "• Tunjuk Diagram B di kanan (Dua Skala Waktu):\n"
        "  - Loop Cepat (biru, tiap 6 detik): hanya penjumlahan & perbandingan O(1), sangat ringan.\n"
        "  - Loop Lambat (oranye, tiap 2 menit): membaca stok koneksi K & laju baru λ → hitung umur koneksi L = K/λ (Hukum Little), "
        "hitung headroom H(t), lalu pasok ambang baru (h↓*, h↑*) ke Loop Cepat.\n"
        "  - Catatan kritis: q₀ TIDAK diperbarui otomatis di loop lambat agar tidak teracuni episode degradasi.")


# ---------------------------------------------------------------------------
# SLIDE 12 — 4. Peta Aksi Sadar-SRLG & Kuantisasi PCC Minimal-Remap
# ---------------------------------------------------------------------------
def build_slide_12(prs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    chrome(s, "4. Solusi · Aktuator PCC", GREEN_DARK, GREEN_PALE,
           "Pengambilan Keputusan Rasio PCC Sadar-SRLG & Perubahan Minimal",
           "Menerjemahkan status jalur menjadi bobot target (menghindari grup risiko bersama) dan remap bucket minimal (Pers. 10).",
           12, "Cui et al. (2002); Cao et al. (2000); Proposal Subbab 2.5.5 Persamaan (10)")

    fit_img(s, os.path.join(ASSETS, "fig12_srlg_remap.png"), MX, 1.06, SW - 2 * MX, 5.32)
    add_takeaway_strip(s, "SRLG + MINIMAL REMAP",
                       "Porsi Starlink yang dievakuasi dialihkan ke FO (bukan ke Starlink lain), dan hanya 1 baris mangle bucket PCC diubah via API-SSL tanpa memutus sesi aktif.",
                       accent=GREEN, bg=GREEN_PALE)

    add_notes(s,
        "SLIDE 12 — PETA AKSI SRLG & MINIMAL-REMAP PCC (1,5 menit):\n"
        "• Tunjuk Panel A (kiri): Karena studi pendahuluan membuktikan peluang SL-B ikut buruk saat SL-A buruk adalah 0,64 "
        "(86× peluang dasar), peta aksi menerapkan 3 aturan: "
        "(1) Jika SL-A dievakuasi → alihkan porsinya ke FO (2/3 FO, 1/3 SL-B), JANGAN ke SL-B! "
        "(2) Jika FO dievakuasi → bagi proporsional ke Starlink sehat. "
        "(3) Jika semua jalur dievakuasi → tahan bobot nominal 1:1:1.\n"
        "• Tunjuk Panel B (kanan, ILUSTRASI N=3): Untuk mengubah rasio 1:1:1 menjadi FO 2/3 & SL-B 1/3, Persamaan (10) memilih "
        "pemetaan dengan perubahan bucket paling sedikit: hanya Bucket 3/1 yang diubah (SL-A → FO), sedangkan 3/0 dan 3/2 TETAP! "
        "Operasi yang sama juga diujikan pada Linux nftables (jhash) sebagai pembanding.")


# ---------------------------------------------------------------------------
# SLIDE 13 — 4. Simulasi Ilustratif 3 Fase (Sebelum, Saat, Setelah) & Penutup
# ---------------------------------------------------------------------------
def build_slide_13(prs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    chrome(s, "4. Simulasi & Penutup", BLUE_DARK, BLUE_PALE,
           "Simulasi Ilustratif: Kondisi Sebelum, Saat, & Setelah Degradasi Jalur",
           "Rangkuman kerja end-to-end sistem usulan dibandingkan PCC statis 1:1:1 beserta rencana validasi bertahap NDLC.",
           13, "Proposal Subbab 2.1, 2.3 (NDLC 3 Bulan), 2.6 (Skenario A–E), & 2.7 (Analisis Data)")

    fit_img(s, os.path.join(ASSETS, "fig13_simulasi_3fase.png"), MX, 1.06, SW - 2 * MX, 5.26)
    add_takeaway_strip(s, "VALIDASI NDLC (3 BLN)",
                       "Diuji bertahap & aman bagi pelanggan: Replay Offline (A–E) → Mode Bayangan + tc/netem (PCC & nftables) → Produksi Aktif Berimbang + Saklar Rollback.",
                       accent=BLUE, bg=BLUE_PALE)

    add_notes(s,
        "SLIDE 13 — SIMULASI 3 FASE & PENUTUP (1,5 menit):\n"
        "• Tegaskan ini adalah [ILUSTRASI SKENARIO 3 FASE] untuk merangkum seluruh cara kerja sistem dari awal sampai akhir.\n"
        "• Tunjuk 3 kartu atas secara berurutan:\n"
        "  - Fase 1 (Hijau, k=1–3): Normal 1:1:1; gangguan 1 target di k=2 diabaikan.\n"
        "  - Fase 2 (Merah, k=4–9): SL-A degradasi → dievakuasi ke FO di k=5 (hanya 1 remap). Saat pulih semu k=7–8 sistem tidak tertipu, "
        "sehingga saat kambuh di k=9 paparan usulan = 0% (batang biru hilang, sementara PCC statis batang merah tetap 33%!).\n"
        "  - Fase 3 (Biru/Oranye, k≥10): Zona penyangga oranye mengumpulkan bukti S↑ sampai melewati ambang adaptif h↑* → pulih aman ke 1:1:1.\n"
        "• Tunjuk pita bawah: Tutup dengan rencana validasi NDLC 3 bulan yang aman bagi pelanggan (Replay → Bayangan + tc/netem → "
        "Produksi aktif blok waktu berimbang dengan saklar rollback). Ucapkan terima kasih dan buka sesi tanya jawab.")


def main():
    gen_visual_assets.generate_all()
    prs = Presentation()
    prs.slide_width = Inches(SW)
    prs.slide_height = Inches(SH)

    build_slide_01(prs)
    build_slide_02(prs)
    build_slide_03(prs)
    build_slide_04(prs)
    build_slide_05(prs)
    build_slide_06(prs)
    build_slide_07(prs)
    build_slide_08(prs)
    build_slide_09(prs)
    build_slide_10(prs)
    build_slide_11(prs)
    build_slide_12(prs)
    build_slide_13(prs)

    prs.save(OUT)
    print(f"SUCCESS -> {OUT} ({len(prs.slides)} slides)")


if __name__ == "__main__":
    main()
