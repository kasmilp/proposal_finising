# -*- coding: utf-8 -*-
"""Render B5-portrait 1:1 print-ready (124 x 134 mm @ 600 DPI + SVG) black-and-white
scientific Flowchart Algoritma CUSUM Dua Arah (Gambar 3, Subbab 1.2.7).

Fixes applied over legacy Gambar 3:
- Eliminates diagonal arrow between decision diamonds (single straight vertical spine)
- Aligns both transition action boxes (DIEVAKUASI / SEHAT) cleanly on one right column
- Uses standard rectangle (process) instead of oval (terminator) for 'Siklus berikutnya: k <- k + 1'
- Lands left return arrow exactly on outer edge of input parallelogram (zero penetration)
- Renders razor-sharp mathtext symbols for B5 printing at 600 DPI

Outputs:
- pemetaan_arsitektur/diagram/flowchart_cusum_dua_arah_B5.png
- pemetaan_arsitektur/diagram/flowchart_cusum_dua_arah_B5.svg
"""
import pathlib
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Polygon, Rectangle

OUT_DIR = pathlib.Path(__file__).resolve().parent
OUT_PNG = OUT_DIR / "flowchart_cusum_dua_arah_B5.png"
OUT_SVG = OUT_DIR / "flowchart_cusum_dua_arah_B5.svg"

FG = "#000000"
BG = "#FFFFFF"

plt.rcParams["font.family"] = "sans-serif"
plt.rcParams["font.sans-serif"] = ["Arial", "DejaVu Sans", "Liberation Sans"]
plt.rcParams["mathtext.fontset"] = "dejavusans"
plt.rcParams["svg.fonttype"] = "none"

# 124 x 141 mm (fits comfortably inside 137 x 212 mm B5 portrait printable area)
FIG_W = 4.8819
FIG_H = 5.5512


def draw_oval(ax, cx, cy, w, h, text, fontsize=7.4, bold=False, lw=1.0, zorder=4):
    r = h / 2.0
    ax.add_patch(FancyBboxPatch(
        (cx - w / 2.0, cy - h / 2.0), w, h,
        boxstyle=f"round,pad=0,rounding_size={r}",
        facecolor=BG, edgecolor=FG, linewidth=lw, zorder=zorder
    ))
    ax.text(cx, cy, text, ha="center", va="center",
            fontsize=fontsize, fontweight="bold" if bold else "normal",
            color=FG, zorder=zorder + 1)
    return {
        "cx": cx, "cy": cy, "w": w, "h": h,
        "top": cy + h / 2.0, "bottom": cy - h / 2.0,
        "left": cx - w / 2.0, "right": cx + w / 2.0,
    }


def draw_para(ax, cx, cy, w, h, text, slant=0.14, fontsize=7.3, lw=0.95, zorder=4):
    hw, hh = w / 2.0, h / 2.0
    pts = [
        (cx - hw + slant, cy + hh),
        (cx + hw + slant, cy + hh),
        (cx + hw - slant, cy - hh),
        (cx - hw - slant, cy - hh),
    ]
    ax.add_patch(Polygon(pts, closed=True, facecolor=BG, edgecolor=FG, linewidth=lw, zorder=zorder))
    ax.text(cx, cy, text, ha="center", va="center",
            fontsize=fontsize, color=FG, linespacing=1.22, zorder=zorder + 1)
    # Exact outer x at y = cy is cx - hw (left) and cx + hw (right)
    return {
        "cx": cx, "cy": cy, "w": w, "h": h,
        "top": cy + hh, "bottom": cy - hh,
        "left": cx - hw, "right": cx + hw,
    }


def draw_rect(ax, cx, cy, w, h, lines, lw=0.95, zorder=4):
    ax.add_patch(Rectangle(
        (cx - w / 2.0, cy - h / 2.0), w, h,
        facecolor=BG, edgecolor=FG, linewidth=lw, zorder=zorder
    ))
    if isinstance(lines, str):
        ax.text(cx, cy, lines, ha="center", va="center",
                fontsize=7.3, color=FG, linespacing=1.25, zorder=zorder + 1)
    else:
        n = len(lines)
        span = h * (0.42 if n == 2 else 0.56)
        ys = [cy] if n == 1 else [cy + span / 2.0 - i * (span / (n - 1)) for i in range(n)]
        for ly, (txt, fs, bld) in zip(ys, lines):
            ax.text(cx, ly, txt, ha="center", va="center",
                    fontsize=fs, fontweight="bold" if bld else "normal",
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
            fontsize=fontsize, color=FG, linespacing=1.22, zorder=zorder + 1)
    return {
        "cx": cx, "cy": cy, "w": w, "h": h,
        "top": cy + hh, "bottom": cy - hh,
        "left": cx - hw, "right": cx + hw,
    }


def draw_ortho_arrow(ax, pts, lw=0.90, zorder=3):
    if len(pts) > 2:
        xs = [p[0] for p in pts[:-1]]
        ys = [p[1] for p in pts[:-1]]
        ax.plot(xs, ys, color=FG, linewidth=lw, solid_joinstyle="miter", zorder=zorder)
    ax.annotate(
        "", xy=pts[-1], xytext=pts[-2],
        arrowprops=dict(
            arrowstyle="-|>,head_length=0.44,head_width=0.24",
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

    cx_m = 1.56   # Main vertical spine (single straight axis!)
    cx_r = 3.74   # Right transition action column (aligned!)
    rail_l = 0.16 # Left return rail
    rail_r = 4.72 # Right merge rail

    # 1. Start terminator (Oval)
    n_start = draw_oval(
        ax, cx_m, 5.28, 2.52, 0.36,
        r"Mulai: $S_\downarrow = S_\uparrow = 0$, status $\leftarrow$ SEHAT",
        fontsize=7.1, bold=False
    )

    # 2. Input probe sample (Parallelogram)
    n_probe = draw_para(
        ax, cx_m, 4.62, 2.26, 0.48,
        "Sampel probe siklus $k$:\npola $y_k$ dari $M$ target",
        slant=0.13, fontsize=7.2
    )

    # 3. Compute LLR (Rectangle)
    n_llr = draw_rect(
        ax, cx_m, 3.90, 2.50, 0.50,
        r"Hitung LLR:   $\ell(y_k) = \ln\,\frac{q_1(y_k)}{q_0(y_k)}$"
    )

    # 4. Update bidirectional CUSUM (Rectangle)
    n_upd = draw_rect(
        ax, cx_m, 3.14, 2.50, 0.54,
        [
            (r"$S_\downarrow \leftarrow \max(0,\; S_\downarrow + \ell(y_k))$", 7.2, False),
            (r"$S_\uparrow \leftarrow \max(0,\; S_\uparrow - \ell(y_k))$", 7.2, False),
        ],
    )

    # 5. Decision 1: SEHAT & S_down >= h_down? (Diamond on cx_m)
    n_d1 = draw_diamond(
        ax, cx_m, 2.30, 2.10, 0.68,
        "Status SEHAT dan\n" + r"$S_\downarrow \geq h_\downarrow$ ?",
        fontsize=7.0
    )
    # Right Action 1: DIEVAKUASI + Reset
    n_a1 = draw_rect(
        ax, cx_r, 2.30, 1.66, 0.54,
        [
            (r"Status $\leftarrow$ DIEVAKUASI", 7.1, True),
            (r"Reset: $S_\downarrow \leftarrow 0,\; S_\uparrow \leftarrow 0$", 6.7, False),
        ],
    )

    # 6. Decision 2: DIEVAKUASI & S_up >= h_up? (Diamond aligned straight below D1 on cx_m!)
    n_d2 = draw_diamond(
        ax, cx_m, 1.38, 2.10, 0.68,
        "Status DIEVAKUASI\n" + r"dan $S_\uparrow \geq h_\uparrow$ ?",
        fontsize=7.0
    )
    # Right Action 2: SEHAT + Reset (aligned straight below A1 on cx_r!)
    n_a2 = draw_rect(
        ax, cx_r, 1.38, 1.66, 0.54,
        [
            (r"Status $\leftarrow$ SEHAT", 7.1, True),
            (r"Reset: $S_\downarrow \leftarrow 0,\; S_\uparrow \leftarrow 0$", 6.7, False),
        ],
    )

    # 7. Keep status (Rectangle on cx_m)
    n_keep = draw_rect(
        ax, cx_m, 0.68, 2.12, 0.34,
        "Status dipertahankan (zona penyangga)"
    )

    # 8. Next cycle (STANDARD PROCESS RECTANGLE, not terminator oval!)
    n_next = draw_rect(
        ax, cx_m, 0.20, 2.12, 0.30,
        r"Siklus berikutnya: $k \leftarrow k + 1$"
    )

    # ------------------------------------------------------------------
    # ORTHOGONAL ARROWS (ZERO DIAGONALS, ZERO PENETRATION!)
    # ------------------------------------------------------------------
    # Main straight vertical spine
    draw_ortho_arrow(ax, [(cx_m, n_start["bottom"]), (cx_m, n_probe["top"])])
    draw_ortho_arrow(ax, [(cx_m, n_probe["bottom"]), (cx_m, n_llr["top"])])
    draw_ortho_arrow(ax, [(cx_m, n_llr["bottom"]), (cx_m, n_upd["top"])])
    draw_ortho_arrow(ax, [(cx_m, n_upd["bottom"]), (cx_m, n_d1["top"])])
    draw_ortho_arrow(ax, [(cx_m, n_d1["bottom"]), (cx_m, n_d2["top"])])
    draw_ortho_arrow(ax, [(cx_m, n_d2["bottom"]), (cx_m, n_keep["top"])])
    draw_ortho_arrow(ax, [(cx_m, n_keep["bottom"]), (cx_m, n_next["top"])])

    # Horizontal 'Ya' branches to right action column
    draw_ortho_arrow(ax, [(n_d1["right"], n_d1["cy"]), (n_a1["left"], n_a1["cy"])])
    draw_ortho_arrow(ax, [(n_d2["right"], n_d2["cy"]), (n_a2["left"], n_a2["cy"])])

    # Labels on branches
    ax.text((n_d1["right"] + n_a1["left"]) / 2.0, n_d1["cy"] + 0.05, "Ya", ha="center", va="bottom", fontsize=6.9, fontweight="bold", color=FG)
    ax.text((n_d2["right"] + n_a2["left"]) / 2.0, n_d2["cy"] + 0.05, "Ya", ha="center", va="bottom", fontsize=6.9, fontweight="bold", color=FG)
    ax.text(cx_m + 0.07, (n_d1["bottom"] + n_d2["top"]) / 2.0, "Tidak", ha="left", va="center", fontsize=6.9, fontweight="bold", color=FG)
    ax.text(cx_m + 0.07, (n_d2["bottom"] + n_keep["top"]) / 2.0 + 0.01, "Tidak", ha="left", va="center", fontsize=6.9, fontweight="bold", color=FG)

    # Right collector rail merging A1 & A2 cleanly into right side of n_next
    ax.plot([n_a1["right"], rail_r, rail_r], [n_a1["cy"], n_a1["cy"], n_next["cy"]], color=FG, linewidth=0.90, zorder=3)
    ax.plot([n_a2["right"], rail_r], [n_a2["cy"], n_a2["cy"]], color=FG, linewidth=0.90, zorder=3)
    draw_ortho_arrow(ax, [(rail_r, n_next["cy"]), (n_next["right"], n_next["cy"])])

    # Left return loop from n_next left -> rail_l -> EXACT outer left edge of n_probe (zero penetration!)
    draw_ortho_arrow(ax, [
        (n_next["left"], n_next["cy"]),
        (rail_l, n_next["cy"]),
        (rail_l, n_probe["cy"]),
        (n_probe["left"], n_probe["cy"]),
    ])

    plt.subplots_adjust(left=0, right=1, top=1, bottom=0)
    fig.savefig(OUT_PNG, dpi=600, facecolor=BG)
    fig.savefig(OUT_SVG, facecolor=BG)
    plt.close(fig)
    print(f"Saved B5 CUSUM Flowchart PNG ({OUT_PNG.stat().st_size:,} bytes) and SVG ({OUT_SVG.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
