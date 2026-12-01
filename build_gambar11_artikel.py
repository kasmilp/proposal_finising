#!/usr/bin/env python3
# language: Python 3.11, file: build_gambar11_artikel.py, runtime: Windows/Linux, dependency: matplotlib.
"""
Gambar 11 — "Main flowchart sistem (loop cepat dan loop lambat)" — versi
gaya artikel ilmiah: latar putih polos, kotak & diamond berbingkai hitam tegas,
panah hitam pejal dengan kepala besar, label Ya/Tidak tebal, jalur ortogonal.

Konten = subbab 2.5.6 Proposal_krm_shr_mekanisme_baru.docx (identik dengan
versi builder lain; hanya gaya yang berbeda).

Run:
  python build_gambar11_artikel.py
Out:
  gambar11_flowchart_artikel.png  (1818 x 2634 = 2x extent 909x1317 di docx)
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Polygon

matplotlib.rcParams["font.sans-serif"] = ["Arial", "DejaVu Sans"]
matplotlib.rcParams["font.family"] = "sans-serif"

# --- kanvas 909 x 1317 (y dari atas) ---
W, H = 909, 1317

BG       = "#FFFFFF"          # latar putih polos (artikel ilmiah)
FILL     = "#FFFFFF"          # isi kotak putih
EDGE     = "#111111"          # bingkai hitam tegas
INK      = "#111111"          # teks utama hitam
SUB      = "#3A3A3A"          # teks sekunder gelap
PILL_FILL = "#E9E9E9"         # pill terminal abu terang
DASH     = "#111111"

RADIUS   = 7                  # radius kecil — gaya teknis
BORDER_LW = 1.8               # tebal bingkai seragam
ARROW_LW = 2.7                # panah pejal
ARROW_MS = 26                 # kepala panah besar (tegas)
DASH_LW  = 2.0

CX = 589
BOX_X0, BOX_X1 = 360, 818
RET_X = 16
CARD_X0, CARD_X1 = 40, 344
RGT_X = 852

STACK = [
    ("pill", 42,  ("START", None)),
    ("box2", 68,  ("Router: /ping ke $M$ target",
                   "per antarmuka WAN (API-SSL, $\\Delta t \\approx 2{,}3$ s)")),
    ("box1", 48,  ("Simpan sampel (record JSONL)", None)),
    ("box1", 48,  ("Bentuk pola $y_\\kappa$  →  hitung $\\ell(y_\\kappa)$",
                   None)),
    ("box2", 68,  ("Perbarui $S^\\downarrow$, $S^\\uparrow$ per jalur",
                   "bandingkan dengan $h^\\downarrow$, $h^\\uparrow$ aktif")),
    ("dia",  100, ("Transisi\nstatus?", None)),
    ("box1", 48,  ("Peta aksi SRLG  →  bobot target $w$", None)),
    ("box2", 68,  ("Kuantisasi $Q_N$", "(perubahan minimal)")),
    ("dia",  110, ("Pemetaan\nbucket\nberubah?", None)),
    ("box2", 68,  ("Tulis pemetaan ke router (API);",
                   "koneksi lama tetap pada jalurnya")),
    ("box1", 48,  ("Catat log keputusan", None)),
    ("pill", 42,  ("Siklus berikutnya", None)),
]
GAP = 44


def layout():
    y, boxes = 33, []
    for kind, h, payload in STACK:
        boxes.append((kind, y, y + h, payload))
        y += h + GAP
    return boxes


def box(ax, x, y0, y1, w, fill=FILL, edge=EDGE, lw=BORDER_LW,
        rounding=RADIUS, ls="-"):
    ax.add_patch(FancyBboxPatch((x, y0), w, y1 - y0,
                                boxstyle=f"round,pad=0,rounding_size={rounding}",
                                facecolor=fill, edgecolor=edge, linewidth=lw,
                                linestyle=ls, mutation_aspect=1))


def pill(ax, cx, y0, y1, w, fill=PILL_FILL):
    box(ax, cx - w / 2, y0, y1, w, fill=fill, rounding=(y1 - y0) / 2)


def diamond(ax, cx, y0, y1, halfw):
    cy = (y0 + y1) / 2
    ax.add_patch(Polygon([[cx, y0], [cx + halfw, cy], [cx, y1],
                          [cx - halfw, cy]], closed=True, facecolor=FILL,
                         edgecolor=EDGE, linewidth=BORDER_LW))


def arrow(ax, p0, p1, head=True, lw=ARROW_LW, ms=ARROW_MS, ls="-"):
    ax.annotate("", xy=p1, xytext=p0,
                arrowprops=dict(arrowstyle="-|>" if head else "-",
                                color=EDGE, lw=lw, ls=ls, mutation_scale=ms,
                                shrinkA=0, shrinkB=0))


def seg(ax, pts, lw=ARROW_LW, ls="-"):
    xs, ys = zip(*pts)
    ax.plot(xs, ys, color=EDGE, lw=lw, ls=ls, solid_capstyle="butt",
            zorder=3)


def txt(ax, cx, cy, s, size, color, weight="normal", ha="center"):
    ax.text(cx, cy, s, fontsize=size, color=color, fontweight=weight,
            ha=ha, va="center", linespacing=1.3, zorder=6)


def branch_label(ax, x, y, s):
    ax.text(x, y, s, fontsize=13, color=INK, fontweight="bold", ha="center",
            va="center", zorder=7,
            bbox=dict(facecolor="white", edgecolor="none", pad=1.6))


def main():
    boxes = layout()
    fig = plt.figure(figsize=(W / 100, H / 100), dpi=200)
    fig.patch.set_facecolor(BG)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, W)
    ax.set_ylim(H, 0)
    ax.axis("off")
    ax.set_facecolor(BG)

    # --- kartu samping (bingkai putus-putus hitam) ---
    box(ax, CARD_X0, 273, 329, CARD_X1 - CARD_X0, edge=DASH, lw=DASH_LW,
        rounding=6, ls=(0, (5, 4)))
    txt(ax, (CARD_X0 + CARD_X1) / 2, 290, "Kalibrasi berlabel", 11.5, INK,
        "bold")
    txt(ax, (CARD_X0 + CARD_X1) / 2, 314, "(berkala)  →  $q_0$", 10.5, SUB)
    arrow(ax, (CARD_X1 + 6, 301), (CX - 6, 301), lw=DASH_LW, ms=22,
          ls=(0, (5, 4)))

    box(ax, CARD_X0, 353, 433, CARD_X1 - CARD_X0, edge=DASH, lw=DASH_LW,
        rounding=6, ls=(0, (5, 4)))
    txt(ax, (CARD_X0 + CARD_X1) / 2, 370,
        "Loop lambat (setiap beberapa menit)", 10.8, INK, "bold")
    txt(ax, (CARD_X0 + CARD_X1) / 2, 391,
        "conntrack  →  stok $N$, laju baru $\\lambda$,", 9.8, SUB)
    txt(ax, (CARD_X0 + CARD_X1) / 2, 408, "umur koneksi, headroom $H$", 9.8,
        SUB)
    txt(ax, (CARD_X0 + CARD_X1) / 2, 424,
        "→  hitung ulang $h^\\downarrow$, $h^\\uparrow$", 9.8, SUB)
    arrow(ax, (CARD_X1 + 6, 393), (CX - 6, 393), lw=DASH_LW, ms=22,
          ls=(0, (5, 4)))

    # --- elemen utama ---
    for kind, y0, y1, payload in boxes:
        if kind == "pill":
            pill(ax, CX, y0, y1, 210 if payload[0] == "START" else 236)
            txt(ax, CX, (y0 + y1) / 2, payload[0], 15, INK, "bold")
        elif kind == "dia":
            diamond(ax, CX, y0, y1, 125)
            txt(ax, CX, (y0 + y1) / 2, payload[0], 15, INK, "bold")
        else:
            box(ax, BOX_X0, y0, y1, BOX_X1 - BOX_X0)
            title, sub = payload
            cy = (y0 + y1) / 2
            if sub:
                txt(ax, CX, cy - 12, title, 15, INK, "bold")
                txt(ax, CX, cy + 13, sub, 10.5, SUB)
            else:
                txt(ax, CX, cy, title, 15, INK, "bold")

    ys = {i: (b[1], b[2]) for i, b in enumerate(boxes)}

    # --- punggung utama (semua berpanah tegas) ---
    for a, b in [(0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (6, 7), (7, 8),
                 (9, 10), (10, 11)]:
        arrow(ax, (CX, ys[a][1]), (CX, ys[b][0]))

    # Ya (kedua diamond) — panah + label tebal
    arrow(ax, (CX, ys[5][1]), (CX, ys[6][0]))
    branch_label(ax, CX + 20, (ys[5][1] + ys[6][0]) / 2, "Ya")
    arrow(ax, (CX, ys[8][1]), (CX, ys[9][0]))
    branch_label(ax, CX + 20, (ys[8][1] + ys[9][0]) / 2, "Ya")

    # Tidak (kiri): diamond → feeder bercabang → garis kembali → probe
    y_stub = ys[5][0] + 50
    seg(ax, [(RET_X, ys[1][0] + 34), (RET_X, ys[11][0] + 21)])
    arrow(ax, (CX - 125, y_stub), (RET_X, y_stub))          # feeder diamond
    arrow(ax, (CX - 118, ys[11][0] + 21), (RET_X, ys[11][0] + 21))  # feeder pill
    arrow(ax, (RET_X, ys[1][0] + 34), (BOX_X0, ys[1][0] + 34))      # ke probe
    branch_label(ax, 405, y_stub - 13, "Tidak")

    # Tidak (kanan): diamond → turun → sisi kanan kotak log
    y_dia = ys[8][0] + 55
    y_log = (ys[10][0] + ys[10][1]) / 2
    arrow(ax, (CX + 125, y_dia), (RGT_X, y_dia), head=False)
    seg(ax, [(RGT_X, y_dia), (RGT_X, y_log)])
    arrow(ax, (RGT_X, y_log), (BOX_X1, y_log))
    branch_label(ax, 774, y_dia - 13, "Tidak")

    out = Path(__file__).resolve().parent / "gambar11_flowchart_artikel.png"
    fig.savefig(out, facecolor=BG, dpi=200)
    print("saved:", out, W * 2, "x", H * 2)


if __name__ == "__main__":
    main()