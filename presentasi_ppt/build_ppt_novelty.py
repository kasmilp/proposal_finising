# -*- coding: utf-8 -*-
"""Build the novelty / contribution deck for the thesis proposal.

Menyusun presentasi "Novelty & Kontribusi Penelitian" dari materi di
`review_jurnal_2023_2026/` dan `pemetaan_novelty/`, memakai diagram PNG hasil
`pemetaan_novelty/diagram/render_png.py` dan helper desain dari
`build_ppt_arsitektur.py` (satu folder, token & font identik).

Run:  python presentasi_ppt/build_ppt_novelty.py
Out:  presentasi_ppt/Novelty_Kontribusi_Penelitian.pptx
"""
import os

from PIL import Image
from pptx import Presentation
from pptx.util import Inches
from pptx.enum.text import PP_ALIGN
from pptx.enum.shapes import MSO_SHAPE

from build_ppt_arsitektur import (
    set_bg, add_text, add_lines, add_rect, add_pill, add_badge,
    header, card, make_cover_bg, ASSETS,
    NAVY, SLATE, MUTED, LINE, BG, WHITE,
    TEAL, TEAL_DARK, TEAL_LIGHT, TEAL_PALE,
    AMBER, AMBER_DARK, AMBER_LIGHT, AMBER_PALE,
    RED, RED_LIGHT, GREEN, GREEN_LIGHT, INDIGO, INDIGO_PALE,
    MONO, SW, SH, M,
)

BASE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(BASE)
IMG = os.path.join(ROOT, "pemetaan_novelty", "diagram")
OUT = os.path.join(BASE, "Novelty_Kontribusi_Penelitian.pptx")
FOOTER = "Novelty & Kontribusi · Proposal Tesis 2026"


# ---------------------------------------------------------------------------
# Helper lokal
# ---------------------------------------------------------------------------
def place_png(slide, name, x, y, max_w, max_h, caption=None):
    """Sisipkan PNG dengan rasio asli, rata kiri-atas di (x, y), dibatasi
    max_w x max_h. Mengembalikan (w, h) gambar yang terpasang."""
    path = os.path.join(IMG, name)
    with Image.open(path) as im:
        iw, ih = im.size
    ratio = iw / float(ih)
    w, h = max_w, max_w / ratio
    if h > max_h:
        h, w = max_h, max_h * ratio
    # kartu putih di belakang gambar
    add_rect(slide, x - 0.10, y - 0.10, w + 0.20, h + 0.20,
             fill=WHITE, line=LINE, radius=0.04)
    slide.shapes.add_picture(path, Inches(x), Inches(y),
                             width=Inches(w), height=Inches(h))
    if caption:
        add_text(slide, x - 0.10, y + h + 0.14, w + 0.20, 0.24, caption,
                 size=7.6, color=MUTED, italic=True, align=PP_ALIGN.CENTER)
    return w, h


def side_notes(slide, x, y, w, title, items, accent=TEAL, gap=0.92,
               tsize=10.5, dsize=8.8):
    """Kolom catatan kanan: judul + daftar (judul, deskripsi)."""
    add_text(slide, x, y, w, 0.24, title, size=8.5, color=accent, bold=True,
             spacing=100)
    yy = y + 0.34
    for i, (t, d) in enumerate(items):
        add_badge(slide, x, yy + 0.02, 0.26, str(i + 1), fill=accent, size=8)
        add_text(slide, x + 0.38, yy - 0.02, w - 0.38, 0.26, t, size=tsize,
                 color=NAVY, bold=True)
        add_text(slide, x + 0.38, yy + 0.25, w - 0.38, 0.6, d, size=dsize,
                 color=SLATE, line_spacing=1.08)
        yy += gap
    return yy


# ---------------------------------------------------------------------------
# Slide 1 — sampul
# ---------------------------------------------------------------------------
def slide_cover(prs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    cover = os.path.join(ASSETS, "cover_bg.png")
    if not os.path.exists(cover):
        make_cover_bg(cover)
    s.shapes.add_picture(cover, 0, 0, width=Inches(SW), height=Inches(SH))

    add_rect(s, 0.86, 1.18, 0.06, 2.35, fill=AMBER, line=None, radius=0.5)
    add_text(s, 1.08, 1.10, 7.0, 0.3, "PROPOSAL TESIS  ·  2026", size=10.5,
             color="F3C98B", bold=True, spacing=180)
    add_text(s, 1.08, 1.48, 9.0, 1.9, "Novelty & Kontribusi\nPenelitian",
             size=42, color=WHITE, bold=True, line_spacing=0.92)
    add_rect(s, 1.10, 3.35, 1.5, 0.045, fill=TEAL, line=None,
             shape=MSO_SHAPE.RECTANGLE)
    add_text(s, 1.08, 3.58, 8.6, 1.05,
             "Mengisi celah delapan literatur 2023–2026 dengan empat titik "
             "kontribusi — dari ambang adaptif hingga rasio hash sadar SRLG",
             size=16.5, color="C9D6E2", line_spacing=1.12)

    add_text(s, 1.08, 5.18, 7.0, 0.3, "Kasmil Papalia  ·  D082252011",
             size=13, color=WHITE, bold=True)
    add_text(s, 1.08, 5.52, 7.4, 0.55,
             "Program Studi Magister Teknik Informatika\n"
             "Fakultas Teknik · Universitas Hasanuddin",
             size=10.5, color="9FB0C0", line_spacing=1.2)

    pills = [("50 paper · 2023–2026", 1.08, 2.35),
             ("8 celah G1–G8", 3.60, 1.75),
             ("4 kontribusi K1–K4", 5.52, 2.10)]
    for txt, x, w in pills:
        add_pill(s, x, 6.48, w, 0.36, txt, fill="133344", color="CFE9E7",
                 size=9)

    add_rect(s, 11.55, 0.72, 1.02, 1.18, fill=WHITE, line=None, radius=0.10)
    s.shapes.add_picture(os.path.join(ASSETS, "logo_unhas.png"),
                         Inches(11.67), Inches(0.80), height=Inches(1.02))


# ---------------------------------------------------------------------------
# Slide 2 — ringkasan eksekutif
# ---------------------------------------------------------------------------
def slide_summary(prs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    set_bg(s, BG)
    header(s, "Ringkasan", "Celah apa, kontribusi apa, klaim bagaimana",
           "Telaah 50 paper (2023–2026) menyaring 8 celah menjadi 4 kontribusi "
           "dengan satu kalimat klaim yang defensible.", 2, footer=FOOTER)

    # celah
    card(s, M, 1.68, 3.95, 4.05, accent=AMBER)
    add_text(s, 0.84, 1.88, 3.4, 0.25, "CELAH LITERATUR", size=9,
             color=AMBER_DARK, bold=True, spacing=120)
    add_text(s, 0.84, 2.14, 3.5, 0.4, "8 celah (G1–G8)", size=20,
             color=NAVY, bold=True)
    gaps = [
        "Rasio PCC/SD-WAN statis (G1)",
        "Ambang QCD dari ARL, bukan konsekuensi keputusan (G2)",
        "Histeresis simetris/heuristik (G3)",
        "Hash belum sadar status jalur (G4)",
        "SRLG hanya primer/backup (G5)",
        "TE LEO di konstelasi (G6)",
        "Biaya tanpa umur koneksi (G7)",
        "Evaluasi E/U/F belum standar (G8)",
    ]
    add_lines(s, 0.84, 2.66, 3.5, 2.9, ["• " + g for g in gaps],
              size=9.4, color=SLATE, line_spacing=1.28)

    # kontribusi
    card(s, 4.69, 1.68, 3.95, 4.05, accent=TEAL)
    add_text(s, 4.97, 1.88, 3.4, 0.25, "KONTRIBUSI", size=9,
             color=TEAL_DARK, bold=True, spacing=120)
    add_text(s, 4.97, 2.14, 3.5, 0.4, "4 titik (K1–K4)", size=20,
             color=NAVY, bold=True)
    ks = [
        ("K1", "Model komitmen per-koneksi", "konsekuensi = f(λ, w, L, G)"),
        ("K2", "Ambang adaptif + headroom", "h↓ ≠ h↑, bukan tebakan"),
        ("K3", "Peta aksi SRLG + minimal-remap", "Starlink → FO, F rendah"),
        ("K4", "Validasi FO+LEO bertahap", "replay → produksi"),
    ]
    yy = 2.70
    for tag, t, d in ks:
        add_pill(s, 4.97, yy, 0.52, 0.26, tag, fill=TEAL, size=7.5)
        add_text(s, 5.62, yy - 0.03, 3.0, 0.24, t, size=10, color=NAVY,
                 bold=True)
        add_text(s, 5.62, yy + 0.22, 3.0, 0.2, d, size=8.4, color=SLATE,
                 font=MONO)
        yy += 0.70

    # klaim aman
    add_rect(s, 8.78, 1.68, 3.95, 4.05, fill=NAVY, line=None, radius=0.06)
    add_text(s, 9.04, 1.88, 3.4, 0.25, "KLAIM YANG DEFENSIBLE", size=9,
             color="9FD7D4", bold=True, spacing=110)
    add_text(s, 9.04, 2.16, 3.45, 0.3, "Bukan klaim baru, tetapi:", size=9.5,
             color="9FB0C0")
    add_text(s, 9.04, 2.46, 3.45, 2.5,
             "«Ambang asimetris yang diturunkan dari konsekuensi keputusan "
             "per-koneksi dan headroom, lalu diterjemahkan menjadi rasio hash "
             "yang sadar SRLG dan meminimalkan perubahan pemetaan, serta "
             "divalidasi bertahap pada jaringan FO+LEO nyata.»",
             size=11, color=WHITE, bold=True, line_spacing=1.18)
    add_rect(s, 9.04, 5.10, 3.4, 0.02, fill="2E4356", line=None,
             shape=MSO_SHAPE.RECTANGLE)
    add_text(s, 9.04, 5.24, 3.4, 0.4,
             "Peringkat defensible:  K2 > K3 > K1 > K4",
             size=9, color="F3C98B", bold=True, font=MONO)

    # agenda chips
    chips = [
        ("01", "Peta celah → kontribusi", "G1–G8 tersambung ke K1–K4"),
        ("02", "Posisi vs literatur", "kuadran kanan-atas kosong"),
        ("03", "Rantai bukti", "RQ → hipotesis → eksperimen → metrik"),
    ]
    x = M
    for num, txt, sub in chips:
        add_rect(s, x, 5.96, 3.95, 0.72, fill=WHITE, line=LINE, radius=0.08)
        add_text(s, x + 0.16, 6.04, 0.35, 0.3, num, size=10, color=TEAL,
                 bold=True)
        add_text(s, x + 0.56, 6.03, 3.2, 0.28, txt, size=9.3, color=NAVY,
                 bold=True)
        add_text(s, x + 0.56, 6.33, 3.2, 0.22, sub, size=7.4, color=SLATE)
        x += 4.24


# ---------------------------------------------------------------------------
# Slide 3 — tiga bidang literatur
# ---------------------------------------------------------------------------
def slide_fields(prs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    set_bg(s, BG)
    header(s, "Landasan", "Tiga bidang literatur, tiga pertanyaan berbeda",
           "Pengelompokan menentukan dari mana celah berasal dan ke mana "
           "kontribusi diarahkan.", 3, footer=FOOTER)

    fields = [
        ("BIDANG 1", "QCD / CUSUM", TEAL, TEAL_PALE,
         "«Kapan jalur berubah?»",
         ["Deteksi sekuensial: CUSUM, quickest change detection",
          "Output: status jalur (SEHAT / DIEVAKUASI)",
          "Celah: G2 ambang dari ARL; G7 model tanpa umur koneksi"],
         "Ketika deteksi optimal secara statistik"),
        ("BIDANG 2", "PCC / Hash / SD-WAN", AMBER, AMBER_PALE,
         "«Bagaimana trafik dibagi per koneksi?»",
         ["Rantai: SD-WAN (keputusan) → kuantisasi (rasio) → PCC/hash (realisasi)",
          "Output: bobot hash yang sampai ke aktuator",
          "Celah: G1 rasio statis; G4 hash tanpa status; G8 evaluasi E/U/F"],
         "Satu-satunya bidang yang output-nya menyentuh aktuator"),
        ("BIDANG 3", "SRLG / Histeresis / LEO", INDIGO, INDIGO_PALE,
         "«Risiko bersama bagaimana, kapan pindah?»",
         ["Handover margin, jalur disjoint, TE di dalam konstelasi",
          "Output: batasan risiko dan timing perpindahan",
          "Celah: G3 margin heuristik; G5 primer/backup; G6 TE konstelasi"],
         "Risiko sudah dipetakan, tetapi belum sampai ke rasio"),
    ]
    x = M
    for tag, name, col, tint, question, items, foot in fields:
        add_rect(s, x, 1.68, 3.95, 4.30, fill=WHITE, line=LINE, radius=0.06)
        add_rect(s, x, 1.68, 3.95, 0.07, fill=col, line=None, radius=0.5)
        add_text(s, x + 0.24, 1.86, 3.4, 0.24, tag, size=8.5, color=col,
                 bold=True, spacing=120)
        add_text(s, x + 0.24, 2.12, 3.5, 0.34, name, size=15, color=NAVY,
                 bold=True)
        add_rect(s, x + 0.24, 2.56, 3.47, 0.44, fill=tint, line=None,
                 radius=0.10)
        add_text(s, x + 0.34, 2.64, 3.3, 0.3, question, size=9.4,
                 color=col, bold=True)
        add_lines(s, x + 0.24, 3.14, 3.5, 1.9, ["• " + i for i in items],
                  size=9.2, color=SLATE, line_spacing=1.22, space_after=4)
        add_rect(s, x + 0.24, 5.28, 3.47, 0.5, fill=tint, line=None,
                 radius=0.10)
        add_text(s, x + 0.34, 5.36, 3.3, 0.36, foot, size=8.2, color=col,
                 bold=True, line_spacing=1.0)
        x += 4.24

    add_rect(s, M, 6.18, 12.13, 0.6, fill=NAVY, line=None, radius=0.08)
    add_text(s, 0.80, 6.30, 11.7, 0.36,
             "Mengapa Bidang 2 menjadi tulang punggung: tanpa lapisan rasio "
             "per-koneksi (K1), «cost-aware threshold» dari Bidang 1 tetap "
             "generik seperti quality control.",
             size=9.6, color=WHITE, bold=True, align=PP_ALIGN.CENTER)


# ---------------------------------------------------------------------------
# Slide 4 — peta celah -> kontribusi (PNG 01)
# ---------------------------------------------------------------------------
def slide_gapmap(prs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    set_bg(s, BG)
    header(s, "Peta celah", "Delapan celah tersambung ke empat kontribusi",
           "Setiap panah didukung paper pembeda; tidak ada celah tanpa "
           "kontribusi, tidak ada kontribusi tanpa celah.", 4, footer=FOOTER)

    place_png(s, "01_gap_ke_kontribusi.png", 0.72, 1.66, 7.62, 5.22,
              caption="pemetaan_novelty/diagram/01_gap_ke_kontribusi.png")

    side_notes(s, 8.68, 1.70, 4.05, "CARA MEMBACA", [
        ("Bipartit: G → K", "G1 misalnya melayang ke K1 dan K2 — satu celah "
                             "bisa dijawab lebih dari satu kontribusi."),
        ("Warna = kontribusi", "Panah amber berujung K2, indigo ke K3, "
                               "teal ke K1, hijau ke K4."),
        ("Peringkat defensible", "K2 > K3 > K1 > K4: K2 paling kuat karena "
                                 "menghubungkan QCD dengan konsekuensi keputusan; K1 jembatan."),
    ], accent=AMBER, gap=1.30)

    add_rect(s, 8.68, 5.72, 4.05, 1.0, fill=AMBER_PALE, line=AMBER_LIGHT,
             radius=0.08)
    add_text(s, 8.84, 5.82, 3.75, 0.8,
             "Tanpa K1, K2 hanya «cost-aware threshold» generik yang sudah "
             "ada di quality control (P39/P40).",
             size=8.8, color=AMBER_DARK, bold=True, line_spacing=1.1)


# ---------------------------------------------------------------------------
# Slide 5 — peta posisi (PNG 02)
# ---------------------------------------------------------------------------
def slide_position(prs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    set_bg(s, BG)
    header(s, "Posisi", "Di mana usulan berdiri terhadap literatur",
           "Sumbu X: granularitas keputusan · Sumbu Y: dasar ambang dari "
           "heuristik menuju konsekuensi keputusan + headroom.", 5, footer=FOOTER)

    place_png(s, "02_peta_posisi.png", 0.72, 1.66, 7.48, 5.22,
              caption="pemetaan_novelty/diagram/02_peta_posisi.png")

    side_notes(s, 8.60, 1.70, 4.13, "TEMUAN POSISI", [
        ("Kuadran kanan-atas kosong", "Belum ada paper yang menggabungkan "
                                      "ambang dari konsekuensi keputusan + headroom dengan "
                                      "rasio hash per-koneksi sadar SRLG."),
        ("Tetangga terdekat", "P04/P38 cost-aware multipath (per-paket, tanpa "
                              "hash) dan P13/P14 kuantisasi hash (kapasitas "
                              "server, tanpa konsekuensi keputusan)."),
        ("Wilayah usulan", "K1–K4 — satu-satunya penghuni kuadran tersebut."),
    ], accent=GREEN, gap=1.34)

    add_rect(s, 8.60, 5.86, 4.13, 0.86, fill=GREEN_LIGHT, line=None,
             radius=0.08)
    add_text(s, 8.76, 5.96, 3.8, 0.66,
             "Kualifikasi wajib: «sejauh penelusuran penulis pada literatur "
             "2023–2026» — jangan tulis «belum ada penelitian yang…» tanpa "
             "batasan ini.",
             size=8.4, color=TEAL_DARK, bold=True, line_spacing=1.08)


# ---------------------------------------------------------------------------
# Slide 6 — matriks kebaruan (PNG 03)
# ---------------------------------------------------------------------------
def slide_matrix(prs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    set_bg(s, BG)
    header(s, "Kebaruan", "Komponen per komponen: yang sudah ada vs yang baru",
           "Kebaruan tidak berada di komponen tunggal, melainkan pada "
           "penurunan ambang dari konsekuensi keputusan dan penerjemahannya ke rasio hash.",
           6, footer=FOOTER)

    place_png(s, "03_matriks_kebaruan.png", 0.72, 1.66, 8.72, 4.72,
              caption="pemetaan_novelty/diagram/03_matriks_kebaruan.png")

    side_notes(s, 9.74, 1.70, 2.99, "INTI", [
        ("Lima komponen", "CUSUM, histeresis, model konsekuensi, SRLG, kuantisasi "
                          "hash — semuanya sudah ada."),
        ("Yang ditambahkan", "Asimetri dari konsekuensi keputusan + headroom; komitmen "
                              "per-koneksi; sadar status; minimal-remap."),
        ("Titik di arsitektur", "C4–C7 dengan ADR-03 s/d ADR-06."),
    ], accent=TEAL, gap=1.30)

    add_rect(s, 0.72, 6.56, 8.72, 0.4, fill=GREEN_LIGHT, line=None,
             radius=0.08)
    add_text(s, 0.86, 6.63, 8.5, 0.26,
             "Bukti pembeda: h↑/h↓ berubah saat H berubah (tercatat "
             "berversi); evakuasi Starlink → FO; remap minim → F rendah.",
             size=8.4, color=TEAL_DARK, bold=True)


# ---------------------------------------------------------------------------
# Slide 7 — empat kontribusi detail
# ---------------------------------------------------------------------------
def slide_contributions(prs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    set_bg(s, BG)
    header(s, "Kontribusi", "Empat titik kontribusi dan paper pembedanya",
           "Setiap kontribusi punya definisi operasional, paper terdekat, dan "
           "jawaban atas rumusan masalah.", 7, footer=FOOTER)

    ks = [
        ("K1", "Model komitmen per-koneksi", TEAL, TEAL_PALE,
         "Keputusan hanya memengaruhi koneksi baru; konsekuensi keputusan salah = "
         "f(laju koneksi baru λ, porsi beban w, umur koneksi L, sisa "
         "degradasi G). Netral-vendor: PCC, nftables, ECMP, SD-WAN.",
         "Pembeda: P38, P40, P19", "RQ1 · H1/H2 · replay + testbed"),
        ("K2", "Ambang adaptif", AMBER, AMBER_PALE,
         "h↓ (evakuasi) dan h↑ (pemulihan) diturunkan dari konsekuensi salah, "
         "konsekuensi tunda, divergensi informasi, dan headroom H — asimetri bukan "
         "parameter tetap melainkan fungsi kapasitas.",
         "Pembeda: P23, P24, P40 · ADR-04", "RQ2 · H1 · E–U frontier + oracle"),
        ("K3", "Peta aksi SRLG + minimal-remap", INDIGO, INDIGO_PALE,
         "Porsi Starlink yang dievakuasi dialihkan ke FO (bukan Starlink "
         "lain); bobot kontinu dikuantisasi ke N bucket dengan perubahan "
         "pemetaan minimum.",
         "Pembeda: P13, P14, P21, P48 · ADR-05/06", "RQ3 · H1b · ablasi A6/A7"),
        ("K4", "Validasi FO+LEO bertahap", GREEN, GREEN_LIGHT,
         "Replay deterministik → mode bayangan (counterfactual) → produksi "
         "aktif bertahap, dengan metrik paparan E, kapasitas tertahan U, frekuensi "
         "rekonfigurasi F, dan QoS sisi klien.",
         "Empiris (satu situs — generalisasi dibatasi)",
         "RQ4 · H1/H2 · produksi A vs D"),
    ]
    coords = [(M, 1.68), (6.78, 1.68), (M, 4.30), (6.78, 4.30)]
    for (kid, t, col, tint, desc, pembeda, rahun), (x, y) in zip(ks, coords):
        add_rect(s, x, y, 5.95, 2.42, fill=WHITE, line=LINE, radius=0.06)
        add_rect(s, x, y, 0.07, 2.42, fill=col, line=None, radius=0.5)
        add_pill(s, x + 0.24, y + 0.16, 0.56, 0.30, kid, fill=col, size=8.5)
        add_text(s, x + 0.94, y + 0.15, 4.8, 0.3, t, size=13, color=NAVY,
                 bold=True)
        add_text(s, x + 0.24, y + 0.58, 5.5, 1.0, desc, size=9.3,
                 color=SLATE, line_spacing=1.14)
        add_rect(s, x + 0.24, y + 1.74, 5.5, 0.30, fill=tint, line=None,
                 radius=0.10)
        add_text(s, x + 0.34, y + 1.79, 5.3, 0.22, pembeda, size=8.2,
                 color=col, bold=True)
        add_text(s, x + 0.24, y + 2.10, 5.5, 0.24, rahun, size=8.4,
                 color=NAVY, bold=True, font=MONO)

    add_text(s, M, 6.94, 12.1, 0.24,
             "K1 adalah jembatan: tanpa komitmen per-koneksi, K2 berhenti pada "
             "«cost-aware threshold» generik yang sudah ada di quality control.",
             size=9, color=SLATE, italic=True)


# ---------------------------------------------------------------------------
# Slide 8 — rantai bukti (PNG 04)
# ---------------------------------------------------------------------------
def slide_chain(prs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    set_bg(s, BG)
    header(s, "Pembuktian", "Setiap kontribusi punya jalur verifikasi",
           "RQ → hipotesis → eksperimen → metrik·indikator; tidak ada klaim "
           "tanpa uji.", 8, footer=FOOTER)

    place_png(s, "04_rantai_bukti.png", 0.72, 1.66, 8.14, 5.24,
              caption="pemetaan_novelty/diagram/04_rantai_bukti.png")

    side_notes(s, 9.18, 1.70, 3.55, "SYARAT RANTAI", [
        ("Definisi E, U, F dulu (R1)", "Tanpa definisi operasional, klaim "
                                       "«E lebih rendah pada U setara» tidak "
                                       "dapat diuji."),
        ("Frontier E–U (R2)", "Bukan satu titik U: beberapa ambang, bandingkan "
                              "matched-U atau luas area di bawah frontier."),
        ("Ablasi A0–A7 (R7)", "Memisahkan K2 dari K3; tanpa itu keduanya "
                              "tidak terpisahkan."),
    ], accent=INDIGO, gap=1.34)

    add_rect(s, 9.18, 5.92, 3.55, 0.8, fill=INDIGO_PALE, line=None,
             radius=0.08)
    add_text(s, 9.34, 6.02, 3.25, 0.6,
             "Robustness: akui asumsi i.i.d., uji autokorelasi residu, "
             "siapkan AR-CuSum (R3).",
             size=8.4, color=INDIGO, bold=True, line_spacing=1.08)


# ---------------------------------------------------------------------------
# Slide 9 — kalimat aman vs overclaim
# ---------------------------------------------------------------------------
def slide_claims(prs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    set_bg(s, BG)
    header(s, "Bahasa klaim", "Menulis novelty tanpa overclaim",
           "Klaim yang paling defensible bukan «PCC dinamis» atau «CUSUM», "
           "tetapi penurunan ambang dari konsekuensi keputusan dan penerjemahannya ke rasio hash.",
           9, footer=FOOTER)

    # jangan
    add_rect(s, M, 1.68, 5.95, 4.4, fill=RED_LIGHT, line=RED, radius=0.06)
    add_text(s, 0.84, 1.86, 5.4, 0.26, "JANGAN TULIS", size=9.5, color=RED,
             bold=True, spacing=120)
    bad = [
        ("«PCC belum pernah diteliti»", "PCC sudah banyak dipakai — yang "
                                        "masih statis adalah rasionya."),
        ("«CUSUM belum pernah dipakai untuk jaringan»", "Sudah dipakai; yang "
                                                        "belum: ambang dari konsekuensi komitmen per-koneksi."),
        ("«algoritma baru» (G4/G5)", "Hanya menggabungkan komponen ada — "
                                     "klaim yang tepat: formulasi minimal-remap dengan batasan SRLG."),
        ("«belum ada penelitian yang…»", "Tanpa kualifikasi — ganti dengan "
                                         "«sejauh penelusuran penulis pada literatur 2023–2026…»"),
    ]
    yy = 2.24
    for t, d in bad:
        add_text(s, 0.84, yy, 5.4, 0.24, "✕  " + t, size=10.2, color=NAVY,
                 bold=True)
        add_text(s, 1.14, yy + 0.25, 5.1, 0.5, d, size=8.8, color=SLATE,
                 line_spacing=1.06)
        yy += 0.92

    # tulis
    add_rect(s, 6.78, 1.68, 5.95, 4.4, fill=GREEN_LIGHT, line=GREEN,
             radius=0.06)
    add_text(s, 7.04, 1.86, 5.4, 0.26, "TULIS (kalimat siap pakai)",
             size=9.5, color=TEAL_DARK, bold=True, spacing=110)
    good = [
        "«Literatur PCC/SD-WAN menunjukkan manfaat pembagian beban adaptif, "
        "tetapi keputusannya belum diturunkan dari konsekuensi komitmen per-koneksi "
        "dan belum diterjemahkan menjadi rasio hash yang stabil.»",
        "«Literatur QCD memberikan optimalitas deteksi, tetapi ambangnya "
        "diturunkan dari batasan alarm palsu, bukan dari konsekuensi evakuasi "
        "versus pemulihan.»",
        "«Literatur SRLG memberikan jalur disjoint, tetapi belum "
        "menghubungkannya dengan kuantisasi bobot hash per-koneksi.»",
    ]
    yy = 2.24
    for i, g in enumerate(good):
        add_badge(s, 7.04, yy + 0.02, 0.26, str(i + 1), fill=TEAL, size=8)
        add_text(s, 7.42, yy - 0.02, 5.0, 1.0, g, size=9.3, color=NAVY,
                 bold=True, line_spacing=1.1)
        yy += 1.24

    add_rect(s, M, 6.24, 12.13, 0.55, fill=NAVY, line=None, radius=0.08)
    add_text(s, 0.80, 6.35, 11.7, 0.3,
             "Kepatuhan: setiap klaim novelty menyebut paper pembeda + "
             "kualifikasi rentang telaah — bukan absolutisme «belum pernah».",
             size=9.4, color=WHITE, bold=True, align=PP_ALIGN.CENTER)


# ---------------------------------------------------------------------------
# Slide 10 — revisi prioritas
# ---------------------------------------------------------------------------
def slide_revisions(prs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    set_bg(s, BG)
    header(s, "Langkah berikut", "Revisi yang menutup celah — prioritas tertinggi",
           "Dari 12 rekomendasi telaah, lima ini yang paling menentukan "
           "kelayakan novelty saat sidang.", 10, footer=FOOTER)

    revs = [
        ("R1", "Definisikan E, U, F secara formal", TEAL,
         "Proporsi koneksi baru di jalur terdegradasi; kapasitas sehat "
         "tertanah; remap per jam. Mendahului hipotesis.",
         "Paper: P04, P38, P41, P12"),
        ("R2", "Ganti «U setara» dengan frontier E–U", AMBER,
         "Kurva beberapa nilai ambang; bandingkan matched-U atau luas area "
         "di bawah frontier.",
         "Paper: P40, P35, P04"),
        ("R3", "Akui asumsi i.i.d. + alternatif", INDIGO,
         "Uji autokorelasi residu, window-limited CUSUM, AR-CuSum sebagai "
         "pembanding robustness.",
         "Paper: P23, P24, P27–P29"),
        ("R7", "Baseline A0–A7 + tuning adil", GREEN,
         "Ablasi sistematis: tanpa A0–A7, kontribusi K2 dan K3 tidak "
         "terpisahkan.",
         "Paper: P12, P19, P20, P38, P40"),
        ("R12", "Subbab 1.5 Kontribusi Penelitian", NAVY,
         "Draft tiga paragraf + tabel kontribusi → RQ → hipotesis → eksperimen "
         "→ metrik sudah tersedia.",
         "Sumber: catatan/07_DRAFT_KONTRIBUSI.md"),
    ]
    coords = [(M, 1.68), (4.69, 1.68), (8.78, 1.68), (M, 3.98),
              (4.69, 3.98)]
    for (rid, t, col, d, src), (x, y) in zip(revs, coords):
        card(s, x, y, 3.95, 2.10, accent=col)
        add_pill(s, x + 0.24, y + 0.14, 0.60, 0.28, rid, fill=col, size=7.5)
        add_text(s, x + 0.96, y + 0.13, 2.9, 0.44, t, size=11, color=NAVY,
                 bold=True, line_spacing=0.98)
        add_text(s, x + 0.24, y + 0.70, 3.5, 0.9, d, size=9, color=SLATE,
                 line_spacing=1.1)
        add_text(s, x + 0.24, y + 1.74, 3.5, 0.24, src, size=7.8, color=col,
                 bold=True)

    # kartu tersisa
    x, y = 8.78, 3.98
    add_rect(s, x, y, 3.95, 2.10, fill=NAVY, line=None, radius=0.06)
    add_text(s, x + 0.24, y + 0.16, 3.4, 0.24, "MENYUSUL", size=9,
             color="9FD7D4", bold=True, spacing=120)
    add_lines(s, x + 0.24, y + 0.48, 3.5, 1.5, [
        "R4  model observasi M=2 diperkuat",
        "R5  tabel aksi 8 status + SRLG",
        "R6  pseudocode kuantisasi + sapuan N",
        "R8  tabel parameter konsekuensi ±25%",
        "R9  evaluasi shadow-mode anti-bias",
        "R10 timeline 3 bulan + pilot",
        "R11 inkonsistensi dokumen",
    ], size=8.6, color="C9D6E2", line_spacing=1.3)

    add_text(s, M, 6.34, 12.1, 0.3,
             "Semua rekomendasi berasal dari review_jurnal_2023_2026/catatan/"
             "03_REVISI_YANG_DISARANKAN.md — tiap butir disertai paper pendukung.",
             size=8.6, color=MUTED, italic=True)


# ---------------------------------------------------------------------------
# Slide 11 — penutup
# ---------------------------------------------------------------------------
def slide_closing(prs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    cover = os.path.join(ASSETS, "cover_bg.png")
    s.shapes.add_picture(cover, 0, 0, width=Inches(SW), height=Inches(SH))
    add_rect(s, 0.86, 0.82, 0.06, 2.9, fill=AMBER, line=None, radius=0.5)
    add_text(s, 1.08, 0.76, 6.0, 0.3, "PENUTUP", size=10, color="F3C98B",
             bold=True, spacing=180)
    add_text(s, 1.08, 1.12, 9.0, 0.6, "Tiga hal yang perlu diingat",
             size=32, color=WHITE, bold=True)

    items = [
        ("01", "Novelty ada pada gabungannya, bukan komponennya.",
         "CUSUM, histeresis, PCC sudah ada — yang baru: ambang dari konsekuensi "
         "komitmen per-koneksi + headroom, diterjemahkan ke rasio hash sadar SRLG."),
        ("02", "Peringkat defensible: K2 > K3 > K1 > K4.",
         "K2 menghubungkan QCD dengan desain ekonomi; K1 adalah jembatan agar "
         "K2 bukan cost-aware generik; K4 empiris satu situs."),
        ("03", "Rantai bukti wajib utuh.",
         "Definisi E/U/F (R1), frontier E–U (R2), robustness i.i.d. (R3), "
         "ablasi A0–A7 (R7) — sebelum klaim apa pun diajukan."),
    ]
    yy = 2.20
    for num, t, d in items:
        add_text(s, 1.08, yy, 0.6, 0.3, num, size=10, color=AMBER, bold=True)
        add_text(s, 1.55, yy - 0.04, 9.6, 0.32, t, size=14, color=WHITE,
                 bold=True)
        add_text(s, 1.55, yy + 0.30, 9.4, 0.45, d, size=9.8, color="B8C8D6",
                 line_spacing=1.1)
        yy += 1.06

    add_text(s, 1.08, 5.72, 6.0, 0.45, "Terima kasih", size=26, color=WHITE,
             bold=True)
    add_text(s, 1.08, 6.22, 7.2, 0.55,
             "Kasmil Papalia · D082252011\n"
             "Magister Teknik Informatika · Universitas Hasanuddin",
             size=9.5, color="9FB0C0", line_spacing=1.2)

    add_pill(s, 9.95, 5.90, 2.35, 0.36, "50 paper → 8 celah → 4 kontribusi",
             fill="133344", color="F3C98B", size=9)

    add_rect(s, 11.55, 0.72, 1.02, 1.18, fill=WHITE, line=None, radius=0.10)
    s.shapes.add_picture(os.path.join(ASSETS, "logo_unhas.png"),
                         Inches(11.67), Inches(0.80), height=Inches(1.02))


# ---------------------------------------------------------------------------
def main():
    prs = Presentation()
    prs.slide_width = Inches(SW)
    prs.slide_height = Inches(SH)

    slide_cover(prs)
    slide_summary(prs)
    slide_fields(prs)
    slide_gapmap(prs)
    slide_position(prs)
    slide_matrix(prs)
    slide_contributions(prs)
    slide_chain(prs)
    slide_claims(prs)
    slide_revisions(prs)
    slide_closing(prs)

    notes = [
        "Deck novelty menyusun hasil telaah 50 paper 2023–2026 menjadi empat "
        "kontribusi. Alur: celah apa, kontribusi apa, posisi di literatur, "
        "bagaimana membuktikannya, dan bagaimana menulisnya tanpa overclaim.",
        "Ringkasan: 8 celah (G1–G8), 4 kontribusi (K1–K4), satu kalimat "
        "klaim defensible. Peringkat kekuatan klaim K2 > K3 > K1 > K4. "
        "Tiga chip bawah menjadi alur presentasi.",
        "Tiga bidang literatur: deteksi (kapan berubah), pembagian beban "
        "per-koneksi (bagaimana dibagi), risiko bersama (kapan pindah). "
        "Bidang 2 unik karena output-nya bobot hash yang sampai ke aktuator — "
        "di situlah K1 dan K3 berakar. Ini menjawab pertanyaan mengapa "
        "PCC/hash/SD-WAN dikelompokkan bersama.",
        "Peta bipartit: tiap celah tersambung ke kontribusi dengan panah "
        "berwarna sesuai tujuannya; G1 dan G7 masing-masing melayang ke dua "
        "kontribusi. Peringkat defensible K2 > K3 > K1 > K4; catatan kritis: "
        "tanpa K1, K2 hanya cost-aware threshold generik.",
        "Peta posisi dua sumbu: granularitas keputusan terhadap dasar ambang. "
        "Kuadran kanan-atas — ambang dari konsekuensi keputusan yang diterjemahkan ke rasio "
        "hash per-koneksi — kosong. Tetangga terdekat P04/P38 dan P13/P14 "
        "masing-masing kehilangan hash dan konsekuensi keputusan. Kualifikasi wajib: sejauh "
        "penelusuran penulis pada literatur 2023–2026.",
        "Matriks kebaruan per komponen: lima komponen sudah ada di literatur; "
        "kolom hijau adalah penambahan nyata. Bukti pembeda ada di tiga titik "
        "arsitektur: ambang berversi (ADR-04), evakuasi Starlink ke FO "
        "(ADR-05), remap minim (ADR-06).",
        "Empat kontribusi dengan definisi operasional dan paper pembeda: K1 "
        "komitmen per-koneksi sebagai jembatan; K2 ambang adaptif sebagai "
        "inti; K3 SRLG + minimal-remap; K4 validasi empiris bertahap dengan "
        "batasan generalisasi satu situs.",
        "Rantai bukti: tiap kontribusi punya RQ, hipotesis, eksperimen, dan "
        "metrik. Syarat: definisi formal E/U/F lebih dulu (R1), frontier E–U "
        "menggantikan U setara tunggal (R2), ablasi A0–A7 memisahkan K2 dari "
        "K3 (R7), dan pengakuan asumsi i.i.d. dengan AR-CuSum (R3).",
        "Bahasa klaim: empat bentuk overclaim yang harus dihindari dan tiga "
        "kalimat siap pakai dari ringkasan review. Prinsipnya: setiap klaim "
        "novelty menyebut paper pembeda dan kualifikasi rentang telaah.",
        "Lima revisi prioritas tertinggi dari 12 rekomendasi, plus tujuh "
        "butir menyusul. Semua sudah disertai paper pendukung di catatan/"
        "03_REVISI_YANG_DISARANKAN.md.",
        "Penutup: novelty pada gabungan, peringkat defensible, rantai bukti "
        "wajib utuh. Terima kasih.",
    ]
    for slide, note in zip(prs.slides, notes):
        slide.notes_slide.notes_text_frame.text = note

    prs.save(OUT)
    print("saved:", OUT, "slides:", len(prs.slides))


if __name__ == "__main__":
    main()