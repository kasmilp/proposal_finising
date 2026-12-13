# -*- coding: utf-8 -*-
"""Render B5-portrait 1:1 print-ready (128 x 136 mm @ 600 DPI + SVG) black-and-white
scientific Diagram Pemilihan Metode (Gambar 2, Subbab 1.2.6) synchronized with
proposal_baru.docx, daftar_istilah_baku.md, and Gambar 11.

Outputs:
- pemetaan_arsitektur/diagram/diagram_pemilihan_metode_B5.png (3024x3213 px @ 600 DPI)
- pemetaan_arsitektur/diagram/diagram_pemilihan_metode_B5.svg (vector)
"""
import pathlib
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Polygon, Rectangle

OUT_DIR = pathlib.Path(__file__).resolve().parent
OUT_PNG = OUT_DIR / "diagram_pemilihan_metode_B5.png"
OUT_SVG = OUT_DIR / "diagram_pemilihan_metode_B5.svg"

FG = "#000000"
BG = "#FFFFFF"

plt.rcParams["font.family"] = "sans-serif"
plt.rcParams["font.sans-serif"] = ["Arial", "DejaVu Sans", "Liberation Sans"]
plt.rcParams["svg.fonttype"] = "none"

# 128 x 136 mm (fits comfortably inside 137 x 212 mm B5 portrait printable area)
FIG_W = 5.0394
FIG_H = 5.3543


def draw_oval(ax, cx, cy, w, h, lines, *, bold_first=False, lw=1.05, zorder=4):
    r = h / 2.0
    ax.add_patch(FancyBboxPatch(
        (cx - w / 2.0, cy - h / 2.0), w, h,
        boxstyle=f"round,pad=0,rounding_size={r}",
        facecolor=BG, edgecolor=FG, linewidth=lw, zorder=zorder
    ))
    if len(lines) == 1:
        ax.text(cx, cy, lines[0][0], ha="center", va="center",
                fontsize=lines[0][1], fontweight="bold" if lines[0][2] else "normal",
                color=FG, zorder=zorder + 1)
    else:
        n = len(lines)
        span = h * 0.36 if n == 2 else h * 0.52
        ys = [cy + span / 2.0 - i * (span / (n - 1)) for i in range(n)]
        for ly, (txt, fs, bld, itl) in zip(ys, lines):
            ax.text(cx, ly, txt, ha="center", va="center",
                    fontsize=fs, fontweight="bold" if bld else "normal",
                    style="italic" if itl else "normal",
                    color=FG, zorder=zorder + 1)
    return {
        "cx": cx, "cy": cy, "w": w, "h": h,
        "top": cy + h / 2.0, "bottom": cy - h / 2.0,
        "left": cx - w / 2.0, "right": cx + w / 2.0,
    }


def draw_rect(ax, cx, cy, w, h, lines, lw=0.95, zorder=4):
    ax.add_patch(Rectangle(
        (cx - w / 2.0, cy - h / 2.0), w, h,
        facecolor=BG, edgecolor=FG, linewidth=lw, zorder=zorder
    ))
    n = len(lines)
    span = h * (0.36 if n == 2 else 0.50)
    ys = [cy] if n == 1 else [cy + span / 2.0 - i * (span / (n - 1)) for i in range(n)]
    for ly, (txt, fs, bld, itl) in zip(ys, lines):
        ax.text(cx, ly, txt, ha="center", va="center",
                fontsize=fs, fontweight="bold" if bld else "normal",
                style="italic" if itl else "normal",
                color=FG, zorder=zorder + 1)
    return {
        "cx": cx, "cy": cy, "w": w, "h": h,
        "top": cy + h / 2.0, "bottom": cy - h / 2.0,
        "left": cx - w / 2.0, "right": cx + w / 2.0,
    }


def draw_diamond(ax, cx, cy, w, h, text, fontsize=7.2, lw=0.95, zorder=4):
    hw, hh = w / 2.0, h / 2.0
    pts = [(cx, cy + hh), (cx + hw, cy), (cx, cy - hh), (cx - hw, cy)]
    ax.add_patch(Polygon(pts, closed=True, facecolor=BG, edgecolor=FG, linewidth=lw, zorder=zorder))
    ax.text(cx, cy, text, ha="center", va="center",
            fontsize=fontsize, color=FG, linespacing=1.18, zorder=zorder + 1)
    return {
        "cx": cx, "cy": cy, "w": w, "h": h,
        "top": cy + hh, "bottom": cy - hh,
        "left": cx - hw, "right": cx + hw,
    }


def draw_arrow(ax, p1, p2, lw=0.92, zorder=3):
    ax.annotate(
        "", xy=p2, xytext=p1,
        arrowprops=dict(
            arrowstyle="-|>,head_length=0.45,head_width=0.25",
            color=FG, lw=lw, shrinkA=0, shrinkB=0,
        ),
        zorder=zorder,
    )


def main():
    fig, ax = plt.subplots(figsize=(FIG_W, FIG_H), dpi=600)
    fig.patch.set_facecolor(BG)
    ax.set_facecolor(BG)
    ax.set_xlim(0.0, FIG_W)
    ax.set_ylim(0.0, FIG_H)
    ax.set_aspect("equal")
    ax.axis("off")

    cx_l = 1.48   # Left decision spine
    cx_r = 3.96   # Right rejected-alternatives column
    w_d = 2.38    # Diamond width
    h_d = 0.84    # Diamond height
    w_r = 1.94    # Right box width
    h_r = 0.72    # Right box height

    # 1. Top terminator (need statement)
    top_oval = draw_oval(
        ax, 1.96, 4.98, 3.74, 0.56,
        [
            ("Kebutuhan: memutuskan evakuasi dan pemulihan", 7.4, True, False),
            ("jalur WAN dari sampel probe yang bising", 7.3, False, False),
        ],
    )

    # 2. Decision 1
    d1 = draw_diamond(ax, cx_l, 4.02, w_d, h_d, "Perlu akumulasi bukti\nlintas waktu?")
    r1 = draw_rect(
        ax, cx_r, 4.02, w_r, h_r,
        [
            ("Skoring Multi-Kriteria", 7.3, True, False),
            ("(SAW, AHP, TOPSIS)", 6.9, False, False),
            ("tanpa memori; rentan transien", 6.6, False, True),
        ],
    )

    # 3. Decision 2
    d2 = draw_diamond(ax, cx_l, 2.94, w_d, h_d, "Tersedia data berlabel\ndan komputasi besar?")
    r2 = draw_rect(
        ax, cx_r, 2.94, w_r, h_r,
        [
            ("Prediksi ML / ANN", 7.3, True, False),
            ("butuh data berlabel besar;", 6.6, False, True),
            ("prediksi Starlink terbatas", 6.6, False, True),
        ],
    )

    # 4. Decision 3
    d3 = draw_diamond(ax, cx_l, 1.86, w_d, h_d, "Perlu kendali alarm palsu\nvs tunda deteksi?")
    r3 = draw_rect(
        ax, cx_r, 1.86, w_r, h_r,
        [
            ("k-Sampel Berturut /", 7.2, True, False),
            ("Pengatur Waktu Tetap", 7.2, True, False),
            ("heuristik; tanpa bobot bukti", 6.6, False, True),
        ],
    )

    # 5. Selected detection core: CUSUM dua arah
    cusum_box = draw_rect(
        ax, cx_l, 1.04, 2.50, 0.46,
        [
            ("CUSUM Dua Arah", 7.5, True, False),
            ("(optimal pada kriteria Lorden)", 6.9, False, False),
        ],
        lw=1.05,
    )

    # 6. Final proposed method terminator (wide pill across bottom, crisp mathtext)
    bot_oval = draw_oval(
        ax, FIG_W / 2.0, 0.32, 4.84, 0.54,
        [
            ("Histeresis Asimetris Sekuensial dengan Ambang Adaptif", 7.5, True, False),
            (r"(ambang $h_\downarrow, h_\uparrow$ diturunkan dari fungsi objektif, komitmen per-koneksi, dan headroom)", 6.5, False, False),
        ],
        lw=1.15,
    )

    # ------------------------------------------------------------------
    # ARROWS & BRANCH LABELS
    # ------------------------------------------------------------------
    # Vertical spine along x = cx_l (lands cleanly on flat top of bot_oval!)
    draw_arrow(ax, (cx_l, top_oval["bottom"]), (cx_l, d1["top"]))
    draw_arrow(ax, (cx_l, d1["bottom"]), (cx_l, d2["top"]))
    draw_arrow(ax, (cx_l, d2["bottom"]), (cx_l, d3["top"]))
    draw_arrow(ax, (cx_l, d3["bottom"]), (cx_l, cusum_box["top"]))
    draw_arrow(ax, (cx_l, cusum_box["bottom"]), (cx_l, bot_oval["top"]))

    # Horizontal branches to rejected alternatives
    draw_arrow(ax, (d1["right"], d1["cy"]), (r1["left"], r1["cy"]))
    draw_arrow(ax, (d2["right"], d2["cy"]), (r2["left"], r2["cy"]))
    draw_arrow(ax, (d3["right"], d3["cy"]), (r3["left"], r3["cy"]))

    # Labels
    ax.text((d1["right"] + r1["left"]) / 2.0, d1["cy"] + 0.06, "Tidak", ha="center", va="bottom", fontsize=7.0, fontweight="bold", color=FG)
    ax.text((d2["right"] + r2["left"]) / 2.0, d2["cy"] + 0.06, "Ya", ha="center", va="bottom", fontsize=7.0, fontweight="bold", color=FG)
    ax.text((d3["right"] + r3["left"]) / 2.0, d3["cy"] + 0.06, "Tidak", ha="center", va="bottom", fontsize=7.0, fontweight="bold", color=FG)

    ax.text(cx_l + 0.08, (d1["bottom"] + d2["top"]) / 2.0, "Ya", ha="left", va="center", fontsize=7.0, fontweight="bold", color=FG)
    ax.text(cx_l + 0.08, (d2["bottom"] + d3["top"]) / 2.0, "Tidak", ha="left", va="center", fontsize=7.0, fontweight="bold", color=FG)
    ax.text(cx_l + 0.08, (d3["bottom"] + cusum_box["top"]) / 2.0, "Ya", ha="left", va="center", fontsize=7.0, fontweight="bold", color=FG)

    plt.subplots_adjust(left=0, right=1, top=1, bottom=0)
    fig.savefig(OUT_PNG, dpi=600, facecolor=BG)
    fig.savefig(OUT_SVG, facecolor=BG)
    plt.close(fig)
    print(f"Saved B5 Diagram Pemilihan Metode PNG ({OUT_PNG.stat().st_size:,} bytes) and SVG ({OUT_SVG.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
