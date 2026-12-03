# -*- coding: utf-8 -*-
"""Build the main proposal deck (latar belakang → kontribusi).

Menyusun presentasi proposal penelitian dari sumber:
  - `docx_text.txt` (proposal utama, subbab 1.1–1.7)
  - `pembelajaran_proposal/` (ringkasan per subbab)
  - `review_jurnal_2023_2026/` (telaah 50 paper, celah G1–G8)
  - `pemetaan_novelty/diagram/01_gap_ke_kontribusi.png`
Memakai helper desain dari `build_ppt_arsitektur.py` (token & font identik).

Run:  python presentasi_ppt/build_ppt_proposal.py
Out:  presentasi_ppt/Proposal_Penelitian.pptx
"""
import os

from PIL import Image
from pptx import Presentation
from pptx.util import Inches
from pptx.enum.text import PP_ALIGN
from pptx.enum.shapes import MSO_SHAPE

from build_ppt_arsitektur import (
    set_bg, add_text, add_lines, add_rect, add_pill, add_badge, add_arrow,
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
OUT = os.path.join(BASE, "Proposal_Penelitian.pptx")
FOOTER = "Proposal Penelitian · Histeresis Asimetris Sekuensial · 2026"


# ---------------------------------------------------------------------------
# Helper lokal
# ---------------------------------------------------------------------------
def place_png(slide, name, x, y, max_w, max_h, caption=None, img_dir=IMG):
    """Sisipkan PNG dengan rasio asli, rata kiri-atas di (x, y), dibatasi
    max_w x max_h. Mengembalikan (w, h) gambar yang terpasang."""
    path = os.path.join(img_dir, name)
    with Image.open(path) as im:
        iw, ih = im.size
    ratio = iw / float(ih)
    w, h = max_w, max_w / ratio
    if h > max_h:
        h, w = max_h, max_h * ratio
    add_rect(slide, x - 0.10, y - 0.10, w + 0.20, h + 0.20,
             fill=WHITE, line=LINE, radius=0.04)
    slide.shapes.add_picture(path, Inches(x), Inches(y),
                             width=Inches(w), height=Inches(h))
    if caption:
        add_text(slide, x - 0.10, y + h + 0.14, w + 0.20, 0.24, caption,
                 size=7.6, color=MUTED, italic=True, align=PP_ALIGN.CENTER)
    return w, h


def flow_box(slide, x, y, w, h, tag, title, desc, col=TEAL, tint=TEAL_PALE):
    """Kotak pada diagram alur: tag kecil + judul + deskripsi."""
    add_rect(slide, x, y, w, h, fill=WHITE, line=LINE, radius=0.08)
    add_rect(slide, x, y, w, 0.06, fill=col, line=None, radius=0.5)
    add_text(slide, x + 0.14, y + 0.14, w - 0.28, 0.2, tag, size=7.4,
             color=col, bold=True, spacing=100)
    add_text(slide, x + 0.14, y + 0.36, w - 0.28, 0.5, title, size=10,
             color=NAVY, bold=True, line_spacing=0.98)
    add_rect(slide, x + 0.14, y + 0.94, w - 0.28, h - 1.08, fill=tint,
             line=None, radius=0.10)
    add_text(slide, x + 0.24, y + 1.00, w - 0.48, h - 1.20, desc, size=7.8,
             color=SLATE, line_spacing=1.06)


# ---------------------------------------------------------------------------
# Slide 1 — sampul
# ---------------------------------------------------------------------------
def slide_cover(prs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    cover = os.path.join(ASSETS, "cover_bg.png")
    if not os.path.exists(cover):
        make_cover_bg(cover)
    s.shapes.add_picture(cover, 0, 0, width=Inches(SW), height=Inches(SH))

    add_rect(s, 0.86, 1.06, 0.06, 3.0, fill=AMBER, line=None, radius=0.5)
    add_text(s, 1.08, 0.98, 7.0, 0.3, "PROPOSAL PENELITIAN  ·  2026", size=10.5,
             color="F3C98B", bold=True, spacing=180)
    add_text(s, 1.08, 1.36, 9.6, 2.1,
             "Histeresis Asimetris\nSekuensial untuk Rasio\nDinamis Multi-WAN",
             size=34, color=WHITE, bold=True, line_spacing=0.94)
    add_rect(s, 1.10, 3.62, 1.5, 0.045, fill=TEAL, line=None,
             shape=MSO_SHAPE.RECTANGLE)
    add_text(s, 1.08, 3.84, 9.4, 0.95,
             "Penyesuaian rasio pembagian beban per-koneksi yang diturunkan dari "
             "konsekuensi keputusan per-koneksi — studi kasus PCC pada Router MikroTik dengan satu "
             "jalur FO dan dua jalur satelit LEO Starlink.",
             size=14.5, color="C9D6E2", line_spacing=1.14)

    add_text(s, 1.08, 5.18, 7.0, 0.3, "Kasmil Papalia  ·  D082252011",
             size=13, color=WHITE, bold=True)
    add_text(s, 1.08, 5.52, 7.4, 0.55,
             "Program Studi Magister Teknik Informatika\n"
             "Fakultas Teknik · Universitas Hasanuddin",
             size=10.5, color="9FB0C0", line_spacing=1.2)

    pills = [("Latar belakang & literatur", 1.08, 2.75),
             ("Rumusan masalah & hipotesis", 4.00, 3.00),
             ("Tujuan & kontribusi", 7.16, 2.30)]
    for txt, x, w in pills:
        add_pill(s, x, 6.48, w, 0.36, txt, fill="133344", color="CFE9E7",
                 size=9)

    add_rect(s, 11.55, 0.72, 1.02, 1.18, fill=WHITE, line=None, radius=0.10)
    s.shapes.add_picture(os.path.join(ASSETS, "logo_unhas.png"),
                         Inches(11.67), Inches(0.80), height=Inches(1.02))


# ---------------------------------------------------------------------------
# Slide 2 — latar belakang
# ---------------------------------------------------------------------------
def slide_background(prs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    set_bg(s, BG)
    header(s, "Latar belakang", "PCC statis tidak menyadari kondisi jalur",
           "Topologi tiga jalur (1 FO + 2 Starlink) membuat keputusan rasio tetap "
           "menyimpan beban pada jalur yang terbukti buruk.", 2, footer=FOOTER)

    # konteks
    card(s, M, 1.68, 4.55, 4.42, accent=TEAL)
    add_text(s, 0.84, 1.88, 4.0, 0.25, "KONTEKS LOKASI", size=9,
             color=TEAL_DARK, bold=True, spacing=120)
    add_text(s, 0.84, 2.14, 4.1, 0.4, "RT/RW Net · 3 jalur WAN", size=17,
             color=NAVY, bold=True)
    ctx = [
        "1 jalur Fiber Optic (IndiHome) + 2 terminal Starlink LEO.",
        "Konfigurasi eksisting: PCC statis rasio 1:1:1 — keputusan tetap "
        "walau kualitas jalur berubah.",
        "LEO dinamis: outage, burst packet loss, rekonfigurasi 15 detik; "
        "curah hujan prediktor terkuat penurunan throughput.",
        "Dua Starlink berbagi cuaca & konstelasi → satu Shared Risk Link "
        "Group (SRLG), bukan cadangan independen.",
        "Jalur FO punya episode degradasi sendiri — bukan acuan selalu sehat.",
    ]
    add_lines(s, 0.84, 2.66, 4.0, 3.3, ["• " + t for t in ctx],
              size=9.4, color=SLATE, line_spacing=1.24, space_after=5)

    # studi pendahuluan
    card(s, 5.40, 1.68, 4.55, 4.42, accent=AMBER)
    add_text(s, 5.66, 1.88, 4.0, 0.25, "STUDI PENDAHULUAN", size=9,
             color=AMBER_DARK, bold=True, spacing=120)
    add_text(s, 5.66, 2.14, 4.1, 0.4, "10 jam rekaman probe", size=17,
             color=NAVY, bold=True)
    add_text(s, 5.66, 2.54, 4.1, 0.24, "13 & 17 November 2026", size=8.6,
             color=MUTED, font=MONO)
    pre = [
        "Korelasi degradasi Starlink A–B pada siklus sama: 0,70–0,78.",
        "Malam 17 Nov: 76% siklus buruk berasal dari jalur FO.",
        "Rekaman 13 Nov — beban pada jalur terbukti buruk (60 detik berikut):",
    ]
    add_lines(s, 5.66, 2.88, 4.0, 1.2, ["• " + t for t in pre],
              size=9.4, color=SLATE, line_spacing=1.2, space_after=4)
    # mini tabel hasil
    rows = [
        ("PCC statis 1:1:1", "6,52%", "—"),
        ("k-sampel-berturut", "5,94%", "38 /jam"),
        ("CUSUM simetris", "2,39%", "12,8 /jam"),
        ("CUSUM asimetris 4×", "0,26%", "1,6 /jam"),
    ]
    yy = 4.06
    add_rect(s, 5.66, yy, 4.03, 0.26, fill=AMBER_PALE, line=None, radius=0.2)
    for lbl, x in (("KEBIJAN", 5.76), ("E", 8.34), ("F/jam", 9.14)):
        add_text(s, x, yy + 0.03, 1.4, 0.2, lbl, size=7.4, color=AMBER_DARK,
                 bold=True, spacing=80)
    yy += 0.30
    for i, (lbl, e, f) in enumerate(rows):
        if i % 2 == 0:
            add_rect(s, 5.66, yy - 0.02, 4.03, 0.30, fill=BG, line=None,
                     radius=0.16)
        col = GREEN if i == 3 else NAVY
        add_text(s, 5.76, yy + 0.03, 2.6, 0.22, lbl, size=8.6, color=SLATE,
                 bold=(i == 3))
        add_text(s, 8.34, yy + 0.03, 0.9, 0.22, e, size=9, color=col,
                 bold=True, font=MONO)
        add_text(s, 9.14, yy + 0.03, 0.9, 0.22, f, size=9, color=SLATE,
                 font=MONO)
        yy += 0.34
    add_text(s, 5.66, yy + 0.04, 4.0, 0.46,
             "Malam bersih: asimetri yang sama menahan kapasitas Starlink "
             "sehat 4,6% — dan 17,8% pada rasio 8×.",
             size=8.4, color=AMBER_DARK, italic=True, line_spacing=1.06)

    # klaim inti
    card(s, 10.25, 1.68, 2.48, 4.42, fill=NAVY, line=None)
    add_text(s, 10.49, 1.88, 2.1, 0.25, "INTI MASALAH", size=9,
             color="9FD7D4", bold=True, spacing=110)
    add_text(s, 10.49, 2.20, 2.05, 3.4,
             "Keputusan rasio tidak «menyadari» kondisi jalur terkini.\n\n"
             "Asimetri terbukti bermanfaat — tetapi besarnya tidak boleh "
             "ditebak); ia harus diturunkan dari konsekuensi keputusan "
             "dan ketersediaan headroom kapasitas.",
             size=9.6, color=WHITE, line_spacing=1.16)
    add_rect(s, 10.49, 5.66, 2.0, 0.02, fill="2E4356", line=None,
             shape=MSO_SHAPE.RECTANGLE)
    add_text(s, 10.49, 5.78, 2.05, 0.24, "λ · w · L · G · H", size=10,
             color="F3C98B", bold=True, font=MONO)

    add_rect(s, M, 6.30, 12.13, 0.5, fill=AMBER_LIGHT, line=None, radius=0.08)
    add_text(s, 0.80, 6.40, 11.7, 0.3,
             "Gap empiris: rasio statis menempatkan 6,52% beban pada jalur "
             "buruk; aturan hitungan tetap hanya menurunkannya ke 5,94% — "
             "deteksi sekuensial + ambang adaptif dibutuhkan.",
             size=9.4, color=AMBER_DARK, bold=True, align=PP_ALIGN.CENTER)


# ---------------------------------------------------------------------------
# Slide 3 — literatur terkait
# ---------------------------------------------------------------------------
def slide_literature(prs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    set_bg(s, BG)
    header(s, "Literatur terkait", "Tiga bidang tinjauan pustaka (subbab 1.2)",
           "Setiap bidang menjawab satu pertanyaan berbeda; celahnya menjadi "
           "titik masuk kontribusi.", 3, footer=FOOTER)

    fields = [
        ("BIDANG 1", "QoS · FO & LEO · PCC / SD-WAN", TEAL, TEAL_PALE,
         "«Bagaimana trafik dibagi & dinilai?»",
         ["QoS 4 parameter sisi klien: delay, jitter, packet loss, throughput",
          "PCC: hash N kelompok, rasio terkuantisasi 1/N, koneksi terikat "
          "jalur awal → komitmen per-koneksi",
          "SD-WAN adaptif, tetapi memilih overlay/situs — bukan rasio "
          "hash per-koneksi"],
         "Celah: rasio statis (G1), evaluasi E/U/F belum standar (G8)"),
        ("BIDANG 2", "Quickest Change Detection · CUSUM", AMBER, AMBER_PALE,
         "«Kapan jalur berubah?»",
         ["CUSUM mengakumulasi LLR; Lorden/Moustakides: optimal asimtotik/eksak",
          "Pertukaran tunda deteksi ↔ ARL alarm palsu; ARL tumbuh eksponensial "
          "terhadap ambang h",
          "Output: status jalur SEHAT / DIEVAKUASI dari probe yang bising"],
         "Celah: ambang dari ARL, bukan konsekuensi keputusan (G2); asumsi i.i.d. (G7)"),
        ("BIDANG 3", "Histeresis · SRLG · Biaya komitmen", INDIGO, INDIGO_PALE,
         "«Kapan pindah, dan ke mana?»",
         ["Histeresis: dua syarat aktivasi/deaktivasi → zona penyangga anti-flapping",
          "Margin di literatur = parameter rekayasa, bukan fungsi konsekuensi/headroom",
          "SRLG: jalur berbagi penyebab degradasi; konsekuensi keputusan = "
          "f(λ, w, L, G)"],
         "Celah: margin heuristik (G3), SRLG primer/backup saja (G5)"),
    ]
    x = M
    for tag, name, col, tint, question, items, foot in fields:
        add_rect(s, x, 1.68, 3.95, 4.30, fill=WHITE, line=LINE, radius=0.06)
        add_rect(s, x, 1.68, 3.95, 0.07, fill=col, line=None, radius=0.5)
        add_text(s, x + 0.24, 1.86, 3.4, 0.24, tag, size=8.5, color=col,
                 bold=True, spacing=120)
        add_text(s, x + 0.24, 2.12, 3.5, 0.5, name, size=13, color=NAVY,
                 bold=True, line_spacing=0.96)
        add_rect(s, x + 0.24, 2.66, 3.47, 0.44, fill=tint, line=None,
                 radius=0.10)
        add_text(s, x + 0.34, 2.74, 3.3, 0.3, question, size=9.4,
                 color=col, bold=True)
        add_lines(s, x + 0.24, 3.24, 3.5, 2.0, ["• " + i for i in items],
                  size=8.9, color=SLATE, line_spacing=1.18, space_after=5)
        add_rect(s, x + 0.24, 5.34, 3.47, 0.5, fill=tint, line=None,
                 radius=0.10)
        add_text(s, x + 0.34, 5.42, 3.3, 0.36, foot, size=8.0, color=col,
                 bold=True, line_spacing=1.0)
        x += 4.24

    add_rect(s, M, 6.18, 12.13, 0.6, fill=NAVY, line=None, radius=0.08)
    add_text(s, 0.80, 6.28, 11.7, 0.42,
             "Telaah 50 paper (2023–2026) pada 10 subbab → 7 temuan utama → "
             "8 celah (G1–G8). Pembeda utama: ambang deteksi yang diturunkan dari "
             "konsekuensi komitmen per-koneksi + headroom, diterjemahkan ke rasio hash sadar SRLG.",
             size=9.2, color=WHITE, bold=True, align=PP_ALIGN.CENTER,
             line_spacing=1.08)


# ---------------------------------------------------------------------------
# Slide 4 — celah → kontribusi (PNG)
# ---------------------------------------------------------------------------
def slide_gapmap(prs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    set_bg(s, BG)
    header(s, "Celah", "Delapan celah literatur tersambung ke empat kontribusi",
           "Telaah 50 paper 2023–2026; tidak ada celah tanpa kontribusi, "
           "tidak ada kontribusi tanpa celah.", 4, footer=FOOTER)

    place_png(s, "01_gap_ke_kontribusi.png", 0.72, 1.66, 7.55, 5.22,
              caption="pemetaan_novelty/diagram/01_gap_ke_kontribusi.png")

    add_text(s, 8.66, 1.70, 4.07, 0.24, "CELAH G1–G8", size=8.5,
             color=AMBER, bold=True, spacing=100)
    gaps = [
        "G1  rasio PCC/SD-WAN statis",
        "G2  ambang QCD dari ARL, bukan konsekuensi keputusan",
        "G3  histeresis simetris/heuristik",
        "G4  hash belum sadar status jalur",
        "G5  SRLG hanya primer/backup",
        "G6  TE LEO di dalam konstelasi",
        "G7  model tanpa umur koneksi",
        "G8  evaluasi E/U/F belum standar",
    ]
    add_lines(s, 8.66, 2.04, 4.07, 2.5, gaps, size=9.4, color=SLATE,
              line_spacing=1.3, space_after=4, font=MONO)

    add_text(s, 8.66, 4.44, 4.07, 0.24, "KONTRIBUSI K1–K4", size=8.5,
             color=TEAL, bold=True, spacing=100)
    ks = [
        "K1  model komitmen per-koneksi",
        "K2  ambang adaptif + headroom",
        "K3  peta aksi SRLG + minimal-remap",
        "K4  validasi FO+LEO bertahap",
    ]
    add_lines(s, 8.66, 4.78, 4.07, 1.3, ks, size=9.4, color=NAVY,
              line_spacing=1.3, space_after=4, font=MONO, bold=True)

    add_rect(s, 8.66, 6.06, 4.07, 0.78, fill=NAVY, line=None, radius=0.08)
    add_text(s, 8.84, 6.14, 3.75, 0.62,
             "Klaim defensible: ambang asimetris dari konsekuensi keputusan + headroom → "
             "rasio hash sadar SRLG → validasi bertahap FO+LEO.",
             size=8.4, color="C9D6E2", bold=True, line_spacing=1.08)


# ---------------------------------------------------------------------------
# Slide 5 — rumusan masalah
# ---------------------------------------------------------------------------
def slide_problem(prs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    set_bg(s, BG)
    header(s, "Rumusan masalah", "Satu pertanyaan utama, empat aspek operasional",
           "Subbab 1.3 — satu pertanyaan tunggal yang dipecah menjadi empat "
           "aspek; tiap aspek punya jawaban rancangan.", 5,
           footer=FOOTER)

    # pertanyaan utama
    add_rect(s, M, 1.68, 12.13, 2.10, fill=NAVY, line=None, radius=0.06)
    add_rect(s, M, 1.68, 0.07, 2.10, fill=AMBER, line=None, radius=0.5)
    add_text(s, 0.84, 1.84, 4.0, 0.24, "PERTANYAAN UTAMA", size=8.8,
             color="F3C98B", bold=True, spacing=120)
    add_text(s, 0.84, 2.12, 11.7, 1.55,
             "«Bagaimana memodifikasi keputusan pembagian beban per-koneksi "
             "multi-WAN agar adaptif terhadap degradasi dan pemulihan, berbasis "
             "ambang asimetris, risiko antarjalur, dan kapasitas cadangan, serta "
             "menghasilkan rasio PCC dengan perubahan pemetaan minimal tanpa "
             "mengurangi pemanfaatan jalur sehat?»",
             size=13, color=WHITE, line_spacing=1.22)

    # empat aspek
    aspects = [
        ("01", "DETEKSI SEKUENSIAL", TEAL, TEAL_PALE,
         "CUSUM dua arah per jalur dari sampel probe biner (buruk/sehat) yang "
         "bising — bukan keputusan per-sampel.", "Jawaban: Bidang 2 · 1.2.6–1.2.7"),
        ("02", "AMBANG ASIMETRIS", AMBER, AMBER_PALE,
         "h↓ (evakuasi) ≠ h↑ (pemulihan) diturunkan dari konsekuensi salah, konsekuensi "
         "tunda, divergensi informasi, dan headroom H.", "Jawaban: K2 · 1.2.8–1.2.9"),
        ("03", "RISIKO BERSAMA", INDIGO, INDIGO_PALE,
         "Porsi Starlink yang dievakuasi dialihkan ke FO (bukan Starlink lain) "
         "karena keduanya berbagi SRLG.", "Jawaban: K3 · 1.2.9 · G5"),
        ("04", "REALISASI RASIO", GREEN, GREEN_LIGHT,
         "Bobot dikuantisasi ke N kelompok hash dengan perubahan pemetaan "
         "minimal → aktuator PCC RouterOS / nftables.", "Jawaban: K1/K3 · 1.2.4"),
    ]
    x = M
    for num, t, col, tint, d, src in aspects:
        add_rect(s, x, 3.96, 2.96, 2.06, fill=WHITE, line=LINE, radius=0.06)
        add_rect(s, x, 3.96, 2.96, 0.07, fill=col, line=None, radius=0.5)
        add_text(s, x + 0.24, 4.14, 0.6, 0.24, num, size=10, color=col,
                 bold=True, font=MONO)
        add_text(s, x + 0.74, 4.13, 2.1, 0.26, t, size=9.4, color=NAVY,
                 bold=True, spacing=60)
        add_text(s, x + 0.24, 4.48, 2.5, 1.1, d, size=8.8, color=SLATE,
                 line_spacing=1.1)
        add_rect(s, x + 0.24, 5.62, 2.5, 0.3, fill=tint, line=None, radius=0.10)
        add_text(s, x + 0.34, 5.68, 2.3, 0.2, src, size=7.6, color=col,
                 bold=True, font=MONO)
        x += 3.10

    add_rect(s, M, 6.30, 12.13, 0.5, fill=TEAL_LIGHT, line=None, radius=0.08)
    add_text(s, 0.80, 6.40, 11.7, 0.3,
             "Hasil yang diuji: E dan F lebih rendah daripada PCC statis, "
             "histeresis k-sampel, dan CUSUM simetris pada U setara — "
             "pemanfaatan jalur sehat tidak dikurangi berlebihan — lewat "
             "H1 (D vs B, D vs C) dan H2 (D vs A).",
             size=9.4, color=TEAL_DARK, bold=True, align=PP_ALIGN.CENTER)


# ---------------------------------------------------------------------------
# Slide 6 — hipotesis
# ---------------------------------------------------------------------------
def slide_hypotheses(prs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    set_bg(s, BG)
    header(s, "Hipotesis", "Dua hipotesis kerja dan satu hipotesis nol",
           "Subbab 1.4 — tiap hipotesis terpasang dengan pembanding, metrik, "
           "dan uji statistiknya.", 6, footer=FOOTER)

    hs = [
        ("H1", "Kerja · stabilitas keputusan", TEAL, TEAL_PALE,
         "Ambang asimetris yang diturunkan dari konsekuensi keputusan per-koneksi menghasilkan "
         "paparan (E) lebih rendah dibanding histeresis k-sampel-berturut dan "
         "CUSUM simetris pada kapasitas tertahan (U) setara, dengan frekuensi "
         "rekonfigurasi (F) lebih rendah.",
         "Uji: D vs B dan D vs C  ·  metrik E, U, F per jam"),
        ("H2", "Kerja · perbaikan QoS", INDIGO, INDIGO_PALE,
         "Pembagian beban per-koneksi dengan lapisan keputusan yang diusulkan "
         "menghasilkan paparan E lebih rendah dan QoS sisi klien (delay, jitter, "
         "packet loss) lebih baik dibanding PCC rasio statis, pada kondisi satu "
         "atau lebih jalur mengalami degradasi.",
         "Uji: D vs A  ·  metrik E dan QoS klien per jam"),
        ("H0", "Nol", RED, RED_LIGHT,
         "Tidak terdapat perbedaan signifikan antara sistem yang diusulkan "
         "dengan pembandingnya — baik PCC statis, histeresis k-sampel-berturut, "
         "maupun CUSUM simetris.",
         "Diterima bila p ≥ α  ·  arah perbedaan tidak sesuai H1/H2"),
    ]
    x = M
    for hid, tag, col, tint, text, meta in hs:
        add_rect(s, x, 1.68, 3.95, 3.02, fill=WHITE, line=LINE, radius=0.06)
        add_rect(s, x, 1.68, 0.07, 3.02, fill=col, line=None, radius=0.5)
        add_pill(s, x + 0.24, 1.84, 0.58, 0.30, hid, fill=col, size=9)
        add_text(s, x + 0.94, 1.86, 2.8, 0.26, tag, size=9, color=col,
                 bold=True, spacing=60)
        add_text(s, x + 0.24, 2.28, 3.5, 1.5, text, size=9.6, color=NAVY,
                 line_spacing=1.14)
        add_rect(s, x + 0.24, 4.04, 3.47, 0.5, fill=tint, line=None,
                 radius=0.10)
        add_text(s, x + 0.34, 4.12, 3.3, 0.36, meta, size=8.2, color=col,
                 bold=True, line_spacing=1.0)
        x += 4.24

    # skenario
    card(s, M, 4.94, 7.55, 1.76, accent=AMBER)
    add_text(s, 0.84, 5.08, 5.0, 0.24, "SKENARIO PENGUJIAN (A–E)", size=8.8,
             color=AMBER_DARK, bold=True, spacing=110)
    scen = [
        "A  PCC statis 1:1:1 (baseline eksisting)",
        "B  Histeresis k-sampel-berturut",
        "C  CUSUM dua arah simetris",
        "D  Usulan: CUSUM + ambang adaptif + SRLG + minimal-remap",
        "E  Acuan batas: FO utama → failover Starlink (penempatan frontier E–U)",
    ]
    add_lines(s, 0.84, 5.36, 7.0, 1.2, scen, size=8.8, color=SLATE,
              line_spacing=1.2, space_after=3, font=MONO)

    # uji statistik
    card(s, 8.40, 4.94, 4.33, 1.76, accent=INDIGO)
    add_text(s, 8.64, 5.08, 3.8, 0.24, "UJI STATISTIK", size=8.8,
             color=INDIGO, bold=True, spacing=110)
    tests = [
        "Prasyarat: uji normalitas data per jam (pasangan).",
        "Normal → uji-t berpasangan; tidak normal → Wilcoxon signed-rank.",
        "α = 0,05 + ukuran efek (Cohen's d/r) + CI bootstrap 95%.",
        "Stratifikasi: cuaca, jam sibuk, headroom, laju koneksi baru.",
    ]
    add_lines(s, 8.64, 5.36, 3.8, 1.2, ["• " + t for t in tests], size=8.6,
              color=SLATE, line_spacing=1.16, space_after=3)

    add_text(s, M, 6.86, 12.1, 0.24,
             "Pengujian berjenjang: replay offline → mode bayangan (pembanding "
             "dihitung dari stream probe sama) → produksi aktif bertahap "
             "(aman sebelum menyentuh trafik pelanggan).",
             size=8.8, color=MUTED, italic=True, align=PP_ALIGN.CENTER)


# ---------------------------------------------------------------------------
# Slide 7 — tujuan penelitian
# ---------------------------------------------------------------------------
def slide_objectives(prs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    set_bg(s, BG)
    header(s, "Tujuan penelitian", "Satu tujuan umum, empat tujuan khusus",
           "Subbab 1.5 — tujuan khusus berurutan sesuai rancangan sistem: model → "
           "deteksi/ambang → pemetaan → evaluasi.", 7, footer=FOOTER)

    # umum
    add_rect(s, M, 1.68, 12.13, 1.34, fill=NAVY, line=None, radius=0.06)
    add_rect(s, M, 1.68, 0.07, 1.34, fill=TEAL, line=None, radius=0.5)
    add_text(s, 0.84, 1.84, 4.0, 0.24, "TUJUAN UMUM", size=8.8,
             color="9FD7D4", bold=True, spacing=120)
    add_text(s, 0.84, 2.12, 11.7, 0.8,
             "Mengembangkan lapisan keputusan histeresis asimetris sekuensial "
             "yang didasarkan pada konsekuensi keputusan per-koneksi untuk penyesuaian rasio dinamis "
             "pembagian beban per-koneksi pada jaringan multi-WAN heterogen (satu "
             "jalur FO dan dua jalur LEO Starlink) yang diwujudkan pada PCC Router "
             "MikroTik, tanpa mengorbankan stabilitas keputusan.",
             size=10.6, color=WHITE, line_spacing=1.14)

    objs = [
        ("T1", "MODEL NETRAL-VENDOR", TEAL, TEAL_PALE,
         "Merumuskan model sistem yang memuat komitmen per-koneksi, aktuator "
         "berbasis hash terkuantisasi, serta metrik paparan (E), kapasitas "
         "tertahan (U), dan frekuensi rekonfigurasi (F).",
         "Luaran: formulasi + definisi operasional E/U/F"),
        ("T2", "DETEKSI + AMBANG", AMBER, AMBER_PALE,
         "Merancang uji CUSUM dua arah berbasis model observasi multi-target "
         "dan menurunkan ambang evakuasi serta pemulihan dari konsekuensi keputusan "
         "per-koneksi dan headroom kapasitas.",
         "Luaran: fungsi h↓(konsekuensi, H) dan h↑(konsekuensi, H)"),
        ("T3", "PEMETAAN + AKTUATOR", INDIGO, INDIGO_PALE,
         "Merancang peta aksi yang memperhitungkan risiko bersama antarjalur dan "
         "kuantisasi rasio dengan perubahan pemetaan minimal — diwujudkan pada "
         "PCC RouterOS (kontroler eksternal) dan nftables Linux sebagai pembanding.",
         "Luaran: peta aksi SRLG + minimal-remap"),
        ("T4", "EVALUASI", GREEN, GREEN_LIGHT,
         "Mengevaluasi sistem terhadap PCC statis, histeresis k-sampel-berturut, "
         "dan CUSUM simetris melalui replay data, mode bayangan, dan penerapan "
         "penerapan aktif pada jaringan produksi, dari sisi E, U, F, dan QoS sisi klien.",
         "Luaran: hasil uji H1 & H2 + frontier E–U"),
    ]
    coords = [(M, 3.24), (6.78, 3.24), (M, 5.06), (6.78, 5.06)]
    for (oid, t, col, tint, d, out), (x, y) in zip(objs, coords):
        add_rect(s, x, y, 5.95, 1.68, fill=WHITE, line=LINE, radius=0.06)
        add_rect(s, x, y, 0.07, 1.68, fill=col, line=None, radius=0.5)
        add_pill(s, x + 0.24, y + 0.16, 0.56, 0.28, oid, fill=col, size=8.5)
        add_text(s, x + 0.94, y + 0.17, 4.8, 0.26, t, size=10, color=NAVY,
                 bold=True, spacing=60)
        add_text(s, x + 0.24, y + 0.52, 5.5, 0.8, d, size=8.9, color=SLATE,
                 line_spacing=1.12)
        add_rect(s, x + 0.24, y + 1.30, 5.5, 0.28, fill=tint, line=None,
                 radius=0.10)
        add_text(s, x + 0.34, y + 1.35, 5.3, 0.2, out, size=7.8, color=col,
                 bold=True, font=MONO)


# ---------------------------------------------------------------------------
# Slide 8 — sistem yang diusulkan (alur)
# ---------------------------------------------------------------------------
def slide_system(prs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    set_bg(s, BG)
    header(s, "Sistem yang diusulkan", "Lapisan keputusan di atas mekanisme PCC",
           "Alur enam tahap (subbab 1.2.10); logika keputusan terpisah dari data "
           "plane router lewat kontroler eksternal.", 8, footer=FOOTER)

    steps = [
        ("TAHAP 1", "Probe aktif", "M target per jalur; sampel biner buruk/sehat "
         "(hilang paket atau RTT > median + 30 ms).", TEAL, TEAL_PALE),
        ("TAHAP 2", "Model observasi", "Pola pengamatan tiap siklus diubah "
         "menjadi log-likelihood ratio (LLR).", TEAL, TEAL_PALE),
        ("TAHAP 3", "CUSUM dua arah", "Statistik degradasi & pemulihan "
         "diakumulasi per jalur, dibatasi nol (Page, 1954).", AMBER, AMBER_PALE),
        ("TAHAP 4", "Ambang adaptif", "h↓ ≠ h↑ diturunkan dari konsekuensi salah, "
         "konsekuensi tunda, divergensi, dan headroom H.", AMBER, AMBER_PALE),
        ("TAHAP 5", "Peta aksi SRLG", "Status → bobot target; Starlink yang "
         "dievakuasi dialihkan ke FO (bukan Starlink lain).", INDIGO, INDIGO_PALE),
        ("TAHAP 6", "Kuantisasi + aktuator", "Bobot ke N bucket, minimal-remap, "
         "ditulis ke PCC RouterOS / nftables.", GREEN, GREEN_LIGHT),
    ]
    x = 0.6
    w = 1.90
    gap = 0.165
    for tag, title, desc, col, tint in steps:
        flow_box(s, x, 1.74, w, 2.66, tag, title, desc, col=col, tint=tint)
        x += w + gap
    # panah
    x = 0.6
    for i in range(6):
        if i < 5:
            add_arrow(s, x + w + 0.02, 3.07, x + w + gap - 0.02, 3.07,
                      color=SLATE, width=1.4, tail=True)
        x += w + gap

    # dua loop
    card(s, M, 4.66, 5.95, 1.62, accent=TEAL)
    add_text(s, 0.84, 4.80, 5.4, 0.24, "DUA SKALA WAKTU", size=8.8,
             color=TEAL_DARK, bold=True, spacing=110)
    loops = [
        "Loop cepat (detik): probe → LLR → akumulasi → perbandingan ambang "
        "— ringan, hanya penjumlahan & banding.",
        "Loop lambat (menit): estimasi parameter keputusan (λ, w, L, G) dan pembaruan "
        "headroom H → penyesuaian h↓ / h↑.",
    ]
    add_lines(s, 0.84, 5.08, 5.4, 1.1, ["• " + t for t in loops], size=8.9,
              color=SLATE, line_spacing=1.14, space_after=5)

    card(s, 6.78, 4.66, 5.95, 1.62, accent=INDIGO)
    add_text(s, 7.02, 4.80, 5.4, 0.24, "SIFAT RANCANGAN", size=8.8,
             color=INDIGO, bold=True, spacing=110)
    props = [
        "Netral-vendor: PCC hanyalah aktuator; model berlaku untuk ECMP, "
        "nftables, atau kebijakan jalur SD-WAN.",
        "Hanya koneksi baru yang terpengaruh (komitmen per-koneksi) — koneksi "
        "berjalan tidak pernah diputus.",
    ]
    add_lines(s, 7.02, 5.08, 5.4, 1.1, ["• " + t for t in props], size=8.9,
              color=SLATE, line_spacing=1.14, space_after=5)

    add_text(s, M, 6.54, 12.1, 0.24,
             "Kerangka pengembangan NDLC: Analysis → Design → Simulation "
             "Prototyping → Implementation → Monitoring → Management.",
             size=8.8, color=MUTED, italic=True, align=PP_ALIGN.CENTER)


# ---------------------------------------------------------------------------
# Slide 9 — kontribusi
# ---------------------------------------------------------------------------
def slide_contributions(prs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    set_bg(s, BG)
    header(s, "Kontribusi", "Empat titik kontribusi dan bukti pembedanya",
           "Kebaruan tidak ada pada komponen tunggal (CUSUM, histeresis, PCC sudah "
           "ada), melainkan pada penurunan ambang dari konsekuensi keputusan dan penerjemahannya "
           "ke rasio hash.", 9, footer=FOOTER)

    ks = [
        ("K1", "Model komitmen per-koneksi", TEAL, TEAL_PALE,
         "Keputusan hanya memengaruhi koneksi baru; konsekuensi keputusan salah = "
         "f(laju koneksi baru λ, porsi beban w, umur koneksi L, sisa degradasi G). "
         "Netral-vendor: PCC, nftables, ECMP, SD-WAN.",
         "Pembeda: P38, P40, P19 · G1/G7"),
        ("K2", "Ambang adaptif", AMBER, AMBER_PALE,
         "h↓ dan h↑ diturunkan dari konsekuensi salah, konsekuensi tunda, divergensi "
         "informasi, dan headroom H — asimetri bukan parameter tetap, melainkan "
         "fungsi kapasitas. Peringkat defensible tertinggi.",
         "Pembeda: P23, P24, P40 · ADR-04 · G2/G3"),
        ("K3", "Peta aksi SRLG + minimal-remap", INDIGO, INDIGO_PALE,
         "Porsi Starlink yang dievakuasi dialihkan ke FO (bukan Starlink lain); "
         "bobot kontinu dikuantisasi ke N bucket dengan perubahan pemetaan "
         "minimum agar F rendah.",
         "Pembeda: P13, P14, P21, P48 · ADR-05/06 · G4/G5"),
        ("K4", "Validasi FO+LEO bertahap", GREEN, GREEN_LIGHT,
         "Replay deterministik → mode bayangan (counterfactual) → produksi "
         "aktif bertahap, dengan metrik paparan E, kapasitas tertahan U, "
         "frekuensi rekonfigurasi F, dan QoS sisi klien.",
         "Empiris satu situs · generalisasi dibatasi · G6/G8"),
    ]
    coords = [(M, 1.78), (6.78, 1.78), (M, 4.40), (6.78, 4.40)]
    for (kid, t, col, tint, desc, pembeda), (x, y) in zip(ks, coords):
        add_rect(s, x, y, 5.95, 2.42, fill=WHITE, line=LINE, radius=0.06)
        add_rect(s, x, y, 0.07, 2.42, fill=col, line=None, radius=0.5)
        add_pill(s, x + 0.24, y + 0.16, 0.56, 0.30, kid, fill=col, size=8.5)
        add_text(s, x + 0.94, y + 0.15, 4.8, 0.3, t, size=13, color=NAVY,
                 bold=True)
        add_text(s, x + 0.24, y + 0.58, 5.5, 1.2, desc, size=9.3,
                 color=SLATE, line_spacing=1.14)
        add_rect(s, x + 0.24, y + 1.94, 5.5, 0.30, fill=tint, line=None,
                 radius=0.10)
        add_text(s, x + 0.34, y + 1.99, 5.3, 0.22, pembeda, size=8.0,
                 color=col, bold=True, font=MONO)

    add_rect(s, M, 6.96, 12.13, 0.42, fill=NAVY, line=None, radius=0.08)
    add_text(s, 0.80, 7.03, 11.7, 0.28,
             "Kalimat klaim: «ambang asimetris diturunkan dari konsekuensi komitmen "
             "per-koneksi dan headroom, diterjemahkan menjadi rasio hash sadar "
             "SRLG dengan pemetaan minimal, divalidasi bertahap pada FO+LEO nyata.»",
             size=8.8, color=WHITE, bold=True, align=PP_ALIGN.CENTER)


# ---------------------------------------------------------------------------
# Slide 10 — penutup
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
        ("01", "Masalahnya empiris, bukan asumsi.",
         "PCC statis 1:1:1 menempatkan 6,52% beban pada jalur terbukti buruk; "
         "dua Starlink berkorelasi 0,70–0,78 sehingga bukan cadangan independen."),
        ("02", "Hipotesisnya teruji dan berpasangan.",
         "H1 (D vs B/C: E & F lebih rendah pada U setara), H2 (D vs A: E lebih "
         "rendah + QoS lebih baik), uji-t berpasangan/Wilcoxon pada α = 0,05."),
        ("03", "Kontribusinya ada pada penurunan ambang dari konsekuensi keputusan.",
         "K1 komitmen per-koneksi → K2 ambang adaptif + headroom → K3 peta "
         "aksi SRLG + minimal-remap → K4 validasi bertahap replay→produksi."),
    ]
    yy = 2.20
    for num, t, d in items:
        add_text(s, 1.08, yy, 0.6, 0.3, num, size=10, color=AMBER, bold=True)
        add_text(s, 1.55, yy - 0.04, 9.8, 0.32, t, size=14, color=WHITE,
                 bold=True)
        add_text(s, 1.55, yy + 0.30, 9.6, 0.5, d, size=9.8, color="B8C8D6",
                 line_spacing=1.1)
        yy += 1.06

    add_text(s, 1.08, 5.72, 6.0, 0.45, "Terima kasih", size=26, color=WHITE,
             bold=True)
    add_text(s, 1.08, 6.22, 7.2, 0.55,
             "Kasmil Papalia · D082252011\n"
             "Magister Teknik Informatika · Universitas Hasanuddin",
             size=9.5, color="9FB0C0", line_spacing=1.2)

    add_pill(s, 9.95, 5.90, 2.4, 0.36, "50 paper → 8 celah → 4 kontribusi",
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
    slide_background(prs)
    slide_literature(prs)
    slide_gapmap(prs)
    slide_problem(prs)
    slide_hypotheses(prs)
    slide_objectives(prs)
    slide_system(prs)
    slide_contributions(prs)
    slide_closing(prs)

    notes = [
        "Deck proposal utama: latar belakang & literatur → rumusan masalah → "
        "hipotesis → tujuan → sistem & kontribusi. Judul lengkap: Histeresis "
        "Asimetris Sekuensial untuk Penyesuaian Rasio Dinamis Pembagian Beban "
        "Multi-WAN FO dan Satelit LEO (studi kasus PCC MikroTik).",
        "Latar belakang: topologi RT/RW Net 1 FO + 2 Starlink, PCC statis 1:1:1. "
        "Studi pendahuluan 10 jam rekaman (13 & 17 Nov 2026): korelasi Starlink "
        "0,70–0,78, 76% siklus buruk dari FO, dan skala E dari 6,52% (statis) "
        "hingga 0,26% (asimetris 4×) — tetapi asimetri 8× menahan 17,8% kapasitas "
        "sehat, jadi besarnya harus diturunkan dari konsekuensi keputusan + headroom.",
        "Literatur terkait dipetakan ke tiga bidang sesuai subbab 1.2: "
        "QoS/FO-LEO/PCC-SD-WAN (bagaimana dibagi), QCD/CUSUM (kapan berubah), "
        "histeresis/SRLG/konsekuensi keputusan (kapan pindah & ke mana). Telaah 50 paper 2023–2026 "
        "→ 7 temuan → 8 celah G1–G8.",
        "Peta celah → kontribusi (bipartit G→K): tiap celah tersambung ke "
        "kontribusi dengan panah berwarna. Klaim paling defensible: ambang dari "
        "konsekuensi komitmen per-koneksi + headroom yang diterjemahkan ke rasio hash "
        "sadar SRLG — peringkat K2 > K3 > K1 > K4.",
        "Rumusan masalah 1.3 kini satu pertanyaan tunggal: memodifikasi keputusan "
        "pembagian beban per-koneksi multi-WAN agar adaptif terhadap degradasi dan "
        "pemulihan, berbasis ambang asimetris, risiko antarjalur, dan kapasitas "
        "cadangan, dengan rasio PCC minimal-remap tanpa mengurangi pemanfaatan "
        "jalur sehat. Dipecah jadi empat aspek operasional: deteksi sekuensial, "
        "ambang adaptif, risiko bersama SRLG, dan realisasi rasio "
        "minimal-remap pada PCC. Hasil yang diuji: E & F lebih rendah pada U "
        "setara.",
        "Hipotesis 1.4: H1 = D vs B dan D vs C (E & F lebih rendah pada U "
        "setara), H2 = D vs A (E lebih rendah + QoS lebih baik), H0 = tidak ada "
        "perbedaan signifikan. Skenario A–E; uji-t berpasangan atau Wilcoxon, "
        "α = 0,05, plus ukuran efek dan CI bootstrap 95%.",
        "Tujuan 1.5: umum (lapisan keputusan histeresis asimetris berbasis konsekuensi "
        "pada multi-WAN 1 FO + 2 LEO diwujudkan di PCC MikroTik) dan empat "
        "khusus berurutan: model netral-vendor + metrik E/U/F → CUSUM dua arah "
        "+ ambang dari konsekuensi keputusan → peta aksi SRLG + minimal-remap → evaluasi vs "
        "A/B/C lewat replay, mode bayangan, produksi aktif.",
        "Sistem usulan (1.2.10): enam tahap probe → model observasi → CUSUM dua "
        "arah → ambang adaptif → peta aksi SRLG → kuantisasi + aktuator. Dua "
        "skala waktu: loop cepat detik (ringan), loop lambat menit (estimasi "
        "konsekuensi/headroom). Netral-vendor; hanya koneksi baru terpengaruh.",
        "Kontribusi: K1 komitmen per-koneksi (jembatan), K2 ambang adaptif + "
        "headroom (inti, defensible tertinggi), K3 peta aksi SRLG + minimal-remap, "
        "K4 validasi bertahap FO+LEO. Kebaruan pada gabungan, bukan komponen "
        "tunggal.",
        "Penutup: tiga hal — masalah empiris, hipotesis teruji berpasangan, "
        "kontribusi pada penurunan ambang dari konsekuensi keputusan. Terima kasih.",
    ]
    for slide, note in zip(prs.slides, notes):
        slide.notes_slide.notes_text_frame.text = note

    prs.save(OUT)
    print("saved:", OUT, "slides:", len(prs.slides))


if __name__ == "__main__":
    main()