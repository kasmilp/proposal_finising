#!/usr/bin/env python3
# language: Python 3.11, file: build_gambar11.py, runtime: Windows/Linux, dependency: matplotlib.
"""
Gambar 11 (TOC) / "Main flowchart sistem (loop cepat dan loop lambat)" —
perapian ulang gaya referensi: latar hitam, kotak cream seragam, diamond biru,
kartu samping dengan konektor putus-putus, jalur ortogonal (tanpa kurva aneh).

Konten mengikuti subbab 2.5.6 Proposal_krm_shr_mekanisme_baru.docx:
langkah 1–5 + loop lambat + kalibrasi berlabel.

Run:
  python build_gambar11.py
Out:
  gambar11_main_flowchart.png   (1818 x 2634 px = 2x ukuran tampil 909x1317,
  rasio identik dengan image13.png di docx sehingga extent tidak berubah)
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Polygon

matplotlib.rcParams["font.sans-serif"] = ["Arial", "DejaVu Sans"]
matplotlib.rcParams["font.family"] = "sans-serif"

# --- kanvas (satuan piksel tampil 909 x 1317, y dari atas) ---
W, H = 909, 1317

BG        = "#000000"          # hitam polos (sesuai permintaan)
CREAM     = "#F3F0EA"
INK       = "#16181C"
SUB       = "#878C95"
DIA_FILL  = "#CFE3F6"
DIA_INK   = "#17457E"
LINE      = "#A6ABB4"
LABEL     = "#C6CAD1"

RADIUS    = 14                 # radius sudut seragam kotak & kartu
ARROW_LW  = 2.4                # tebal garis seragam
ARROW_MS  = 17                 # ukuran kepala panah seragam

CX = 589                 # sumbu utama
BOX_X0, BOX_X1 = 360, 818
RET_X = 16               # garis kembali (kiri)
CARD_X0, CARD_X1 = 40, 344
RGT_X = 852              # jalur "Tidak" kanan

# tinggi elemen: pill 42, box 1/2 baris 48/68, diamond 100/110
STACK = [  # (jenis, tinggi, isi)
    ("pill", 42,  ("START", None, 14.5, False)),
    ("box2", 68,  ("Router: /ping ke $M$ target",
                   "per antarmuka WAN (API-SSL, $\\Delta t \\approx 2{,}3$ s)",
                   14.5, False)),
    ("box1", 48,  ("Simpan sampel (record JSONL)", None, 14.5, False)),
    ("box1", 48,  ("Bentuk pola $y_\\kappa$  →  hitung $\\ell(y_\\kappa)$",
                   None, 14.5, False)),
    ("box2", 68,  ("Perbarui $S^\\downarrow$, $S^\\uparrow$ per jalur",
                   "bandingkan dengan $h^\\downarrow$, $h^\\uparrow$ aktif",
                   14.5, False)),
    ("dia",  100, ("Transisi\nstatus?", None, 15.0, True)),
    ("box1", 48,  ("Peta aksi SRLG  →  bobot target $w$", None, 14.5, False)),
    ("box2", 68,  ("Kuantisasi $Q_N$", "(perubahan minimal)", 14.5, False)),
    ("dia",  110, ("Pemetaan\nbucket\nberubah?", None, 14.0, True)),
    ("box2", 68,  ("Tulis pemetaan ke router (API);",
                   "koneksi lama tetap pada jalurnya", 14.5, False)),
    ("box1", 48,  ("Catat log keputusan", None, 14.5, False)),
    ("pill", 42,  ("Siklus berikutnya", None, 14.5, False)),
]
GAP = 44


def layout():
    y, boxes = 33, []
    for kind, h, payload in STACK:
        boxes.append((kind, y, y + h, payload))
        y += h + GAP
    return boxes


def rrect(ax, x, y0, y1, w, fill, rounding=12, line=None):
    ax.add_patch(FancyBboxPatch((x, y0), w, y1 - y0,
                                boxstyle=f"round,pad=0,rounding_size={rounding}",
                                facecolor=fill, edgecolor=line or "none",
                                linewidth=1.2, mutation_aspect=1))


def pill(ax, cx, y0, y1, w, fill):
    rrect(ax, cx - w / 2, y0, y1, w, fill, rounding=(y1 - y0) / 2)


def diamond(ax, cx, y0, y1, halfw, fill):
    cy = (y0 + y1) / 2
    ax.add_patch(Polygon([[cx, y0], [cx + halfw, cy], [cx, y1],
                          [cx - halfw, cy]], closed=True, facecolor=fill,
                         edgecolor="none"))


def arrow(ax, p0, p1, head=True, lw=ARROW_LW, ls="-"):
    ax.annotate("", xy=p1, xytext=p0,
                arrowprops=dict(arrowstyle="-|>" if head else "-",
                                color=LINE, lw=lw, ls=ls,
                                mutation_scale=ARROW_MS, shrinkA=0,
                                shrinkB=0))


def seg(ax, pts, lw=ARROW_LW, ls="-"):
    xs, ys = zip(*pts)
    ax.plot(xs, ys, color=LINE, lw=lw, ls=ls, solid_capstyle="butt",
            zorder=3)


def txt(ax, cx, cy, s, size, color, weight="normal", ha="center"):
    ax.text(cx, cy, s, fontsize=size, color=color, fontweight=weight,
            ha=ha, va="center", linespacing=1.28, zorder=5)


def main():
    boxes = layout()
    fig = plt.figure(figsize=(W / 100, H / 100), dpi=200)
    fig.patch.set_facecolor(BG)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, W)
    ax.set_ylim(H, 0)          # y meningkat ke bawah
    ax.axis("off")
    ax.set_facecolor(BG)

    # --- kartu samping + konektor putus-putus (ujung menyentuh punggung) ---
    # kartu A: kalibrasi (jendela kosong E3→E4, y=301)
    rrect(ax, CARD_X0, 273, 329, CARD_X1 - CARD_X0, CREAM, rounding=RADIUS)
    txt(ax, (CARD_X0 + CARD_X1) / 2, 290, "Kalibrasi berlabel", 11.5, INK,
        "bold")
    txt(ax, (CARD_X0 + CARD_X1) / 2, 314,
        "(berkala)  →  $q_0$", 10.5, SUB)
    arrow(ax, (CARD_X1 + 4, 301), (CX - 5, 301), head=True, lw=1.8,
          ls=(0, (5, 4)))

    # kartu B: loop lambat (jendela E4→E5, y=393)
    rrect(ax, CARD_X0, 353, 433, CARD_X1 - CARD_X0, CREAM, rounding=RADIUS)
    txt(ax, (CARD_X0 + CARD_X1) / 2, 370,
        "Loop lambat (setiap beberapa menit)", 10.8, INK, "bold")
    txt(ax, (CARD_X0 + CARD_X1) / 2, 391,
        "conntrack  →  stok $N$, laju baru $\\lambda$,", 9.8, SUB)
    txt(ax, (CARD_X0 + CARD_X1) / 2, 408,
        "umur koneksi, headroom $H$", 9.8, SUB)
    txt(ax, (CARD_X0 + CARD_X1) / 2, 424,
        "→  hitung ulang $h^\\downarrow$, $h^\\uparrow$", 9.8, SUB)
    arrow(ax, (CARD_X1 + 4, 393), (CX - 5, 393), head=True, lw=1.8,
          ls=(0, (5, 4)))

    # --- elemen utama ---
    for kind, y0, y1, payload in boxes:
        if kind == "pill":
            pill(ax, CX, y0, y1, 210 if payload[0] == "START" else 236, CREAM)
            txt(ax, CX, (y0 + y1) / 2, payload[0], 15, INK)
        elif kind == "dia":
            diamond(ax, CX, y0, y1, 125, DIA_FILL)
            txt(ax, CX, (y0 + y1) / 2, payload[0], payload[2], DIA_INK,
                "bold")
        else:
            rrect(ax, BOX_X0, y0, y1, BOX_X1 - BOX_X0, CREAM,
                  rounding=RADIUS)
            title, sub, size, _ = payload
            cy = (y0 + y1) / 2
            if sub:
                txt(ax, CX, cy - 12, title, 15, INK, "bold")
                txt(ax, CX, cy + 13, sub, 10.5, SUB)
            else:
                txt(ax, CX, cy, title, 15, INK, "bold")

    # --- panah punggung (sesuai urutan stack) ---
    ys = {i: (b[1], b[2]) for i, b in enumerate(boxes)}
    spine = [(0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (6, 7), (7, 8),
             (9, 10), (10, 11)]
    for a, b in spine:
        arrow(ax, (CX, ys[a][1]), (CX, ys[b][0]))
    # Ya: diamond → aksi
    arrow(ax, (CX, ys[5][1]), (CX, ys[6][0]))
    txt(ax, CX + 17, ys[5][1] + 24, "Ya", 12.5, LABEL)
    arrow(ax, (CX, ys[8][1]), (CX, ys[9][0]))
    txt(ax, CX + 17, ys[8][1] + 24, "Ya", 12.5, LABEL)

    # Tidak (kiri): diamond → garis kembali → probe
    y_stub_l = ys[5][0] + 50
    seg(ax, [(CX - 125, y_stub_l), (RET_X, y_stub_l)])
    txt(ax, 405, y_stub_l - 11, "Tidak", 12.5, LABEL)
    seg(ax, [(RET_X, ys[1][0] + 34), (RET_X, ys[11][0] + 21)])
    seg(ax, [(RET_X, ys[11][0] + 21), (CX - 118, ys[11][0] + 21)])
    arrow(ax, (RET_X, ys[1][0] + 34), (BOX_X0, ys[1][0] + 34))

    # Tidak (kanan): diamond → turun → sisi kanan kotak log
    y_dia = ys[8][0] + 55
    y_log = (ys[10][0] + ys[10][1]) / 2
    seg(ax, [(CX + 125, y_dia), (RGT_X, y_dia), (RGT_X, y_log)])
    arrow(ax, (RGT_X, y_log), (BOX_X1, y_log))
    txt(ax, 772, y_dia - 11, "Tidak", 12.5, LABEL)

    out = Path(__file__).resolve().parent / "gambar11_main_flowchart.png"
    fig.savefig(out, facecolor=BG, dpi=200)
    print("saved:", out, W * 2, "x", H * 2)


if __name__ == "__main__":
    main()