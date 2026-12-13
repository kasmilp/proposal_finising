# -*- coding: utf-8 -*-
"""Render B5-portrait 1:1 print-ready (137 x 198 mm @ 600 DPI + SVG) black-and-white
scientific flowchart of the dual-loop system WITHOUT an embedded thesis title
(caption is placed in Word below the figure, consistent with Figures 1, 3, and 5).

Outputs:
- pemetaan_arsitektur/diagram/flowchart_sistem_dua_loop_B5.png (3236x4677 px @ 600 DPI)
- pemetaan_arsitektur/diagram/flowchart_sistem_dua_loop_B5.svg (vector)
"""
import pathlib
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Polygon, Rectangle

OUT_DIR = pathlib.Path(__file__).resolve().parent
OUT_PNG = OUT_DIR / "flowchart_sistem_dua_loop_B5.png"
OUT_SVG = OUT_DIR / "flowchart_sistem_dua_loop_B5.svg"

FG = "#000000"
BG = "#FFFFFF"

plt.rcParams["font.family"] = "sans-serif"
plt.rcParams["font.sans-serif"] = ["Arial", "DejaVu Sans", "Liberation Sans"]
plt.rcParams["svg.fonttype"] = "none"

# Exact B5 portrait printable width (137 mm = 5.3937 in) x height (198 mm = 7.7953 in)
FIG_W = 5.3937
FIG_H = 7.7953


def draw_oval(ax, cx, cy, w, h, text, fontsize=7.6, bold=True, lw=0.95, zorder=4):
    r = h / 2.0
    patch = FancyBboxPatch(
        (cx - w / 2.0, cy - h / 2.0), w, h,
        boxstyle=f"round,pad=0,rounding_size={r}",
        facecolor=BG, edgecolor=FG, linewidth=lw, zorder=zorder
    )
    ax.add_patch(patch)
    ax.text(
        cx, cy, text, ha="center", va="center",
        fontsize=fontsize, fontweight="bold" if bold else "normal",
        color=FG, linespacing=1.18, zorder=zorder + 1
    )
    return {
        "cx": cx, "cy": cy, "w": w, "h": h,
        "top": (cx, cy + h / 2.0), "bottom": (cx, cy - h / 2.0),
        "left": (cx - w / 2.0, cy), "right": (cx + w / 2.0, cy),
    }


def draw_rect(ax, cx, cy, w, h, text, fontsize=7.2, bold=False, lw=0.88, zorder=4):
    patch = Rectangle(
        (cx - w / 2.0, cy - h / 2.0), w, h,
        facecolor=BG, edgecolor=FG, linewidth=lw, zorder=zorder
    )
    ax.add_patch(patch)
    ax.text(
        cx, cy, text, ha="center", va="center",
        fontsize=fontsize, fontweight="bold" if bold else "normal",
        color=FG, linespacing=1.18, zorder=zorder + 1
    )
    return {
        "cx": cx, "cy": cy, "w": w, "h": h,
        "top": (cx, cy + h / 2.0), "bottom": (cx, cy - h / 2.0),
        "left": (cx - w / 2.0, cy), "right": (cx + w / 2.0, cy),
    }


def draw_para(ax, cx, cy, w, h, text, slant=0.09, fontsize=7.0, lw=0.88, zorder=4):
    hw, hh = w / 2.0, h / 2.0
    pts = [
        (cx - hw + slant, cy + hh),
        (cx + hw + slant, cy + hh),
        (cx + hw - slant, cy - hh),
        (cx - hw - slant, cy - hh),
    ]
    patch = Polygon(pts, closed=True, facecolor=BG, edgecolor=FG, linewidth=lw, zorder=zorder)
    ax.add_patch(patch)
    ax.text(
        cx, cy, text, ha="center", va="center",
        fontsize=fontsize, color=FG, linespacing=1.16, zorder=zorder + 1
    )
    return {
        "cx": cx, "cy": cy, "w": w, "h": h,
        "top": (cx, cy + hh), "bottom": (cx, cy - hh),
        "left": (cx - hw, cy), "right": (cx + hw, cy),
    }


def draw_diamond(ax, cx, cy, w, h, text, fontsize=7.2, bold=True, lw=0.88, zorder=4):
    hw, hh = w / 2.0, h / 2.0
    pts = [
        (cx, cy + hh),
        (cx + hw, cy),
        (cx, cy - hh),
        (cx - hw, cy),
    ]
    patch = Polygon(pts, closed=True, facecolor=BG, edgecolor=FG, linewidth=lw, zorder=zorder)
    ax.add_patch(patch)
    ax.text(
        cx, cy, text, ha="center", va="center",
        fontsize=fontsize, fontweight="bold" if bold else "normal",
        color=FG, linespacing=1.14, zorder=zorder + 1
    )
    return {
        "cx": cx, "cy": cy, "w": w, "h": h,
        "top": (cx, cy + hh), "bottom": (cx, cy - hh),
        "left": (cx - hw, cy), "right": (cx + hw, cy),
    }


def draw_ortho_arrow(ax, pts, lw=0.84, zorder=3):
    if len(pts) > 2:
        xs = [p[0] for p in pts[:-1]]
        ys = [p[1] for p in pts[:-1]]
        ax.plot(xs, ys, color=FG, linewidth=lw, solid_joinstyle="miter", zorder=zorder)
    ax.annotate(
        "",
        xy=pts[-1],
        xytext=pts[-2],
        arrowprops=dict(
            arrowstyle="-|>,head_length=0.42,head_width=0.23",
            color=FG,
            lw=lw,
            shrinkA=0,
            shrinkB=0,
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

    # ------------------------------------------------------------------
    # THIN DASHED CONTAINERS FOR THE TWO PARALLEL LOOPS
    # Expanded cleanly to full height (y = 0.34 .. 7.75) without embedded title
    # ------------------------------------------------------------------
    # Left: Loop Cepat (±6 detik)
    lc_box = Rectangle(
        (0.04, 0.34), 3.16, 7.41,
        facecolor="none", edgecolor=FG, linewidth=0.70,
        linestyle=(0, (3.5, 2.5)), zorder=1
    )
    ax.add_patch(lc_box)
    ax.text(
        0.14, 7.67, "Loop Cepat (±6 detik)",
        ha="left", va="top", fontsize=7.8, fontweight="bold", color=FG, zorder=5
    )

    # Right: Loop Lambat (2 menit)
    ll_box = Rectangle(
        (3.42, 0.34), 1.93, 7.41,
        facecolor="none", edgecolor=FG, linewidth=0.70,
        linestyle=(0, (3.5, 2.5)), zorder=1
    )
    ax.add_patch(ll_box)
    ax.text(
        3.50, 7.67, "Loop Lambat (2 menit)",
        ha="left", va="top", fontsize=7.8, fontweight="bold", color=FG, zorder=5
    )

    # ------------------------------------------------------------------
    # LOOP CEPAT (LEFT) — single clean vertical spine at cx = 1.72
    # ------------------------------------------------------------------
    cx_lc = 1.72
    w_lc = 2.34

    lc_start = draw_oval(
        ax, cx_lc, 7.28, 2.16, 0.33,
        "Mulai dan Inisialisasi Sistem", fontsize=7.5
    )
    lc_probe = draw_para(
        ax, cx_lc, 6.70, 2.24, 0.47,
        "Pengambilan Data Packet Loss & RTT\n(2 Target Ping: FO, Starlink A & B)",
        slant=0.09, fontsize=7.0
    )
    lc_jsonl = draw_rect(
        ax, cx_lc, 6.13, w_lc, 0.31,
        "Penyimpanan Sampel JSONL", fontsize=7.2
    )
    lc_llr = draw_rect(
        ax, cx_lc, 5.57, w_lc, 0.43,
        "Klasifikasi Pola Pengamatan (00/01/10/11)\ndan Perhitungan LLR", fontsize=7.0
    )
    lc_cusum = draw_rect(
        ax, cx_lc, 4.97, w_lc, 0.41,
        "Pembaruan Statistik CUSUM Dua Arah\nSetiap WAN", fontsize=7.1
    )

    # --- INSIDE THICK CONTRIBUTION BOX ---
    lc_cmp = draw_rect(
        ax, cx_lc, 4.26, w_lc, 0.47,
        "Perbandingan Akumulasi Bukti CUSUM\ndengan Ambang Evakuasi & Pemulihan Aktif",
        fontsize=6.9
    )
    lc_dec_st = draw_diamond(
        ax, cx_lc, 3.51, 1.70, 0.60,
        "Status Jalur\nBerubah?", fontsize=7.2
    )
    # --- END THICK CONTRIBUTION BOX ---

    lc_srlg = draw_rect(
        ax, cx_lc, 2.74, w_lc, 0.43,
        "Reset CUSUM & Jalankan Peta Aksi\nBerbasis Risiko Bersama (SRLG)", fontsize=7.1
    )
    lc_quant = draw_rect(
        ax, cx_lc, 2.16, w_lc, 0.41,
        "Kuantisasi Bobot ke N Kelompok Hash\n(Perubahan Minimal)", fontsize=7.1
    )
    lc_dec_map = draw_diamond(
        ax, cx_lc, 1.56, 1.56, 0.50,
        "Pemetaan Hash\nBerubah?", fontsize=7.0
    )
    lc_pcc = draw_rect(
        ax, cx_lc, 1.03, 2.18, 0.34,
        "Perbarui Pemetaan PCC melalui API-SSL*", fontsize=6.8
    )
    lc_log = draw_para(
        ax, cx_lc, 0.61, 1.88, 0.30,
        "Pencatatan Log Keputusan", slant=0.07, fontsize=7.0
    )

    # ------------------------------------------------------------------
    # LOOP LAMBAT (RIGHT) — single clean vertical spine at cx = 4.26
    # ------------------------------------------------------------------
    cx_ll = 4.26
    w_ll = 1.50

    ll_data = draw_para(
        ax, cx_ll, 6.38, 1.44, 0.64,
        "Pengambilan Data Beban\nTrafik, Kapasitas, Stok,\n& Laju Koneksi Baru",
        slant=0.08, fontsize=6.7
    )
    ll_est = draw_rect(
        ax, cx_ll, 5.34, w_ll, 0.50,
        "Estimasi Umur Koneksi\ndan Parameter\nOperasional", fontsize=6.9
    )

    # --- INSIDE THICK CONTRIBUTION BOX ---
    ll_head = draw_rect(
        ax, cx_ll, 4.26, w_ll, 0.47,
        "Perhitungan Headroom\nKapasitas", fontsize=7.0
    )
    ll_thr = draw_rect(
        ax, cx_ll, 3.51, w_ll, 0.62,
        "Penentuan Ambang\nEvakuasi & Pemulihan\nAdaptif (Fungsi Objektif)",
        fontsize=6.7
    )
    # --- END THICK CONTRIBUTION BOX ---

    ll_send = draw_para(
        ax, cx_ll, 2.48, 1.44, 0.58,
        "Pengiriman Nilai Ambang\nAktif ke Keputusan\nLoop Cepat",
        slant=0.08, fontsize=6.7
    )

    # ------------------------------------------------------------------
    # THICK DASHED BOUNDING BOX — RESEARCH CONTRIBUTION (NO LABEL ON LINE!)
    # Encloses EXACTLY 4 blocks across both loops:
    #   lc_cmp, lc_dec_st, ll_head, ll_thr
    # ------------------------------------------------------------------
    contrib_box = Rectangle(
        (0.46, 3.10), 4.62, 1.51,
        facecolor="none", edgecolor=FG, linewidth=1.95,
        linestyle=(0, (5.5, 3.2)), zorder=6
    )
    ax.add_patch(contrib_box)

    # ------------------------------------------------------------------
    # ARROWS — LOOP CEPAT
    # ------------------------------------------------------------------
    draw_ortho_arrow(ax, [lc_start["bottom"], lc_probe["top"]])
    draw_ortho_arrow(ax, [lc_probe["bottom"], lc_jsonl["top"]])
    draw_ortho_arrow(ax, [lc_jsonl["bottom"], lc_llr["top"]])
    draw_ortho_arrow(ax, [lc_llr["bottom"], lc_cusum["top"]])
    draw_ortho_arrow(ax, [lc_cusum["bottom"], lc_cmp["top"]])
    draw_ortho_arrow(ax, [lc_cmp["bottom"], lc_dec_st["top"]])
    draw_ortho_arrow(ax, [lc_dec_st["bottom"], lc_srlg["top"]])
    draw_ortho_arrow(ax, [lc_srlg["bottom"], lc_quant["top"]])
    draw_ortho_arrow(ax, [lc_quant["bottom"], lc_dec_map["top"]])
    draw_ortho_arrow(ax, [lc_dec_map["bottom"], lc_pcc["top"]])
    draw_ortho_arrow(ax, [lc_pcc["bottom"], lc_log["top"]])

    # Parallel start from Mulai -> Loop Lambat top
    draw_ortho_arrow(ax, [lc_start["right"], (cx_ll, lc_start["cy"]), ll_data["top"]])
    ax.text(3.88, 7.33, "Berjalan paralel", ha="center", va="bottom", fontsize=6.4, style="italic", color=FG)

    # Decision Status --(Ya)--> label
    ax.text(1.81, 3.03, "Ya", ha="left", va="center", fontsize=6.9, fontweight="bold", color=FG)

    # Decision Status --(Tidak)--> left return rail (pertahankan status)
    rail_l = 0.24
    ax.plot(
        [lc_dec_st["left"][0], rail_l],
        [lc_dec_st["cy"], lc_dec_st["cy"]],
        color=FG, linewidth=0.84, zorder=3
    )
    ax.text(0.75, 3.56, "Tidak", ha="center", va="bottom", fontsize=6.9, fontweight="bold", color=FG)
    ax.text(0.84, 3.35, "Pertahankan\nstatus", ha="center", va="top", fontsize=6.0, color=FG, linespacing=1.08, zorder=7)

    # Decision Mapping Changed --(Ya)--> label
    ax.text(1.81, 1.25, "Ya", ha="left", va="center", fontsize=6.8, fontweight="bold", color=FG)

    # Decision Mapping Changed --(Tidak)--> right bypass to Log Keputusan (pertahankan pemetaan)
    rail_map = 3.04
    draw_ortho_arrow(
        ax,
        [
            lc_dec_map["right"],
            (rail_map, lc_dec_map["cy"]),
            (rail_map, lc_log["cy"]),
            (lc_log["right"][0] + 0.01, lc_log["cy"]),
        ]
    )
    ax.text(2.74, 1.60, "Tidak", ha="center", va="bottom", fontsize=6.8, fontweight="bold", color=FG)
    ax.text(3.11, 1.09, "Pertahankan pemetaan", ha="center", va="center", rotation=270, fontsize=6.0, color=FG)

    # Loop Cepat return rail from Log Keputusan bottom -> y=0.40 -> left rail -> Probe left
    draw_ortho_arrow(
        ax,
        [
            lc_log["bottom"],
            (cx_lc, 0.40),
            (rail_l, 0.40),
            (rail_l, lc_probe["cy"]),
            (lc_probe["left"][0] - 0.01, lc_probe["cy"]),
        ]
    )
    ax.text(
        0.13, 5.15, "Siklus berikutnya (±6 detik)",
        ha="center", va="center", rotation=90, fontsize=6.6, style="italic", color=FG
    )

    # ------------------------------------------------------------------
    # ARROWS — LOOP LAMBAT & INTER-LOOP FEEDBACK
    # ------------------------------------------------------------------
    draw_ortho_arrow(ax, [ll_data["bottom"], ll_est["top"]])
    draw_ortho_arrow(ax, [ll_est["bottom"], ll_head["top"]])
    draw_ortho_arrow(ax, [ll_head["bottom"], ll_thr["top"]])
    draw_ortho_arrow(ax, [ll_thr["bottom"], ll_send["top"]])

    # Inter-loop feedback: Send active thresholds -> middle corridor x=3.31 -> Compare CUSUM right
    draw_ortho_arrow(
        ax,
        [
            ll_send["left"],
            (3.31, ll_send["cy"]),
            (3.31, lc_cmp["cy"]),
            lc_cmp["right"],
        ]
    )

    # Slow loop return rail: Send bottom -> y=1.88 -> right rail x=5.14 -> up to ll_data right
    rail_r = 5.14
    draw_ortho_arrow(
        ax,
        [
            ll_send["bottom"],
            (cx_ll, 1.88),
            (rail_r, 1.88),
            (rail_r, ll_data["cy"]),
            (ll_data["right"][0] + 0.01, ll_data["cy"]),
        ]
    )
    ax.text(
        5.25, 4.15, "Siklus berikutnya (2 menit)",
        ha="center", va="center", rotation=270, fontsize=6.5, style="italic", color=FG
    )

    # ------------------------------------------------------------------
    # FOOTNOTE (Actuator NAT commitment explanation)
    # ------------------------------------------------------------------
    ax.text(
        FIG_W / 2.0, 0.16,
        "*Keterangan: PCC MikroTik berperan sebagai aktuator implementasi. Perubahan pemetaan PCC\n"
        "hanya berlaku untuk koneksi baru, sedangkan koneksi lama tetap pada gateway awal (tambatan NAT).",
        ha="center", va="center", fontsize=6.4, style="italic", color=FG, linespacing=1.22
    )

    plt.subplots_adjust(left=0, right=1, top=1, bottom=0)
    fig.savefig(OUT_PNG, dpi=600, facecolor=BG)
    fig.savefig(OUT_SVG, facecolor=BG)
    plt.close(fig)
    print(f"Saved clean titleless B5 PNG ({OUT_PNG.stat().st_size:,} bytes) and SVG ({OUT_SVG.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
