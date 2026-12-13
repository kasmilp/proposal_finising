# -*- coding: utf-8 -*-
"""Render high-resolution 16:9 black-and-white scientific flowchart of the
dual-loop adaptive asymmetric sequential hysteresis system (proposal_baru.docx).

Outputs:
- pemetaan_arsitektur/diagram/flowchart_sistem_dua_loop.png (4800x2700 px @ 300 DPI)
- pemetaan_arsitektur/diagram/flowchart_sistem_dua_loop.svg (vector)
"""
import pathlib
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Polygon, Rectangle

OUT_DIR = pathlib.Path(__file__).resolve().parent
OUT_PNG = OUT_DIR / "flowchart_sistem_dua_loop.png"
OUT_SVG = OUT_DIR / "flowchart_sistem_dua_loop.svg"

# Strict black-and-white academic palette
FG = "#000000"
BG = "#FFFFFF"

plt.rcParams["font.family"] = "sans-serif"
plt.rcParams["font.sans-serif"] = ["Arial", "DejaVu Sans", "Liberation Sans"]
plt.rcParams["svg.fonttype"] = "none"


def draw_oval(ax, cx, cy, w, h, text, fontsize=9.2, bold=True, lw=1.35, zorder=4):
    # Pill/oval terminator using FancyBboxPatch with rounding = h/2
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
        color=FG, linespacing=1.22, zorder=zorder + 1
    )
    return {
        "cx": cx, "cy": cy, "w": w, "h": h,
        "top": (cx, cy + h / 2.0), "bottom": (cx, cy - h / 2.0),
        "left": (cx - w / 2.0, cy), "right": (cx + w / 2.0, cy),
    }


def draw_rect(ax, cx, cy, w, h, text, fontsize=8.7, bold=False, lw=1.25, zorder=4):
    patch = Rectangle(
        (cx - w / 2.0, cy - h / 2.0), w, h,
        facecolor=BG, edgecolor=FG, linewidth=lw, zorder=zorder
    )
    ax.add_patch(patch)
    ax.text(
        cx, cy, text, ha="center", va="center",
        fontsize=fontsize, fontweight="bold" if bold else "normal",
        color=FG, linespacing=1.22, zorder=zorder + 1
    )
    return {
        "cx": cx, "cy": cy, "w": w, "h": h,
        "top": (cx, cy + h / 2.0), "bottom": (cx, cy - h / 2.0),
        "left": (cx - w / 2.0, cy), "right": (cx + w / 2.0, cy),
    }


def draw_para(ax, cx, cy, w, h, text, slant=0.22, fontsize=8.6, lw=1.25, zorder=4):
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
        fontsize=fontsize, color=FG, linespacing=1.22, zorder=zorder + 1
    )
    return {
        "cx": cx, "cy": cy, "w": w, "h": h,
        "top": (cx + slant * 0.0, cy + hh),
        "bottom": (cx - slant * 0.0, cy - hh),
        "left": (cx - hw, cy),
        "right": (cx + hw, cy),
    }


def draw_diamond(ax, cx, cy, w, h, text, fontsize=8.7, bold=True, lw=1.25, zorder=4):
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
        color=FG, linespacing=1.18, zorder=zorder + 1
    )
    return {
        "cx": cx, "cy": cy, "w": w, "h": h,
        "top": (cx, cy + hh), "bottom": (cx, cy - hh),
        "left": (cx - hw, cy), "right": (cx + hw, cy),
    }


def draw_ortho_arrow(ax, pts, lw=1.15, head_len=9.5, zorder=3, ls="-"):
    """Draw an orthogonal polyline with a clean arrowhead on the final segment."""
    if len(pts) > 2:
        xs = [p[0] for p in pts[:-1]]
        ys = [p[1] for p in pts[:-1]]
        ax.plot(xs, ys, color=FG, linewidth=lw, linestyle=ls, solid_joinstyle="miter", zorder=zorder)
    ax.annotate(
        "",
        xy=pts[-1],
        xytext=pts[-2],
        arrowprops=dict(
            arrowstyle="-|>,head_length=0.55,head_width=0.30",
            color=FG,
            lw=lw,
            linestyle=ls,
            shrinkA=0,
            shrinkB=0,
        ),
        zorder=zorder,
    )


def main():
    fig, ax = plt.subplots(figsize=(16.0, 9.0), dpi=300)
    fig.patch.set_facecolor(BG)
    ax.set_facecolor(BG)
    ax.set_xlim(0.0, 16.0)
    ax.set_ylim(0.0, 9.0)
    ax.set_aspect("equal")
    ax.axis("off")

    # ------------------------------------------------------------------
    # TITLE (2 balanced lines, academic typography, pure black)
    # ------------------------------------------------------------------
    ax.text(
        8.0, 8.66,
        "Pengembangan Histeresis Asimetris Sekuensial untuk Penyesuaian Rasio Dinamis Pembagian Beban",
        ha="center", va="center", fontsize=12.4, fontweight="bold", color=FG
    )
    ax.text(
        8.0, 8.34,
        "Multi-WAN Fiber Optic dan Satelit LEO (Studi Kasus: PCC pada Router MikroTik)",
        ha="center", va="center", fontsize=11.6, fontweight="bold", color=FG
    )

    # ------------------------------------------------------------------
    # THIN DASHED CONTAINERS FOR THE TWO PARALLEL LOOPS
    # ------------------------------------------------------------------
    # Loop Cepat (Left)
    lc_box = Rectangle(
        (0.28, 0.42), 9.88, 7.62,
        facecolor="none", edgecolor=FG, linewidth=0.95,
        linestyle=(0, (4, 3)), zorder=1
    )
    ax.add_patch(lc_box)
    ax.text(
        0.44, 7.92, "Loop Cepat (±6 detik)",
        ha="left", va="top", fontsize=9.8, fontweight="bold", color=FG, zorder=5
    )

    # Loop Lambat (Right)
    ll_box = Rectangle(
        (10.66, 0.42), 5.06, 7.62,
        facecolor="none", edgecolor=FG, linewidth=0.95,
        linestyle=(0, (4, 3)), zorder=1
    )
    ax.add_patch(ll_box)
    ax.text(
        10.82, 7.92, "Loop Lambat (2 menit)",
        ha="left", va="top", fontsize=9.8, fontweight="bold", color=FG, zorder=5
    )

    # ------------------------------------------------------------------
    # LOOP CEPAT (LEFT) NODES — aligned cleanly on two spines (x=2.55 & x=8.00)
    # ------------------------------------------------------------------
    # Row 1 (y = 7.30): Start & Init
    lc_start = draw_oval(
        ax, 2.50, 7.30, 3.25, 0.58,
        "Mulai dan Inisialisasi Sistem", fontsize=9.1
    )

    # Row 2 (y = 6.28): Observation pipeline L -> R
    lc_probe = draw_para(
        ax, 2.50, 6.28, 3.12, 0.74,
        "Pengambilan Data Packet Loss & RTT\n(2 Target Ping: FO, Starlink A & B)",
        slant=0.17, fontsize=8.3
    )
    lc_jsonl = draw_rect(
        ax, 5.18, 6.28, 1.56, 0.74,
        "Penyimpanan\nSampel JSONL", fontsize=8.3
    )
    lc_llr = draw_rect(
        ax, 8.00, 6.28, 3.56, 0.74,
        "Klasifikasi Pola Pengamatan (00/01/10/11)\ndan Perhitungan LLR", fontsize=8.4
    )

    # Row 3 (y = 5.30): Update CUSUM (OUTSIDE thick contribution box, aligned x=8.00)
    lc_cusum = draw_rect(
        ax, 8.00, 5.30, 3.56, 0.66,
        "Pembaruan Statistik CUSUM Dua Arah\nSetiap WAN", fontsize=8.5
    )

    # Row 4 (y = 4.28): Compare CUSUM vs active thresholds (INSIDE thick box)
    lc_cmp = draw_rect(
        ax, 8.00, 4.28, 3.68, 0.74,
        "Perbandingan Akumulasi Bukti CUSUM\ndengan Ambang Evakuasi & Pemulihan Aktif",
        fontsize=8.4
    )

    # Row 5 (y = 3.18): Decision status changed? (INSIDE thick box)
    lc_dec_st = draw_diamond(
        ax, 8.00, 3.18, 2.78, 0.86,
        "Status Jalur\nBerubah?", fontsize=8.6
    )

    # Row 5 left (OUTSIDE thick box): Keep status
    lc_keep_st = draw_rect(
        ax, 2.75, 3.18, 2.65, 0.58,
        "Pertahankan Status Jalur", fontsize=8.5
    )

    # Row 6 (y = 2.08): SRLG action map -> Quantization (OUTSIDE thick box)
    lc_srlg = draw_rect(
        ax, 8.00, 2.08, 3.66, 0.66,
        "Reset CUSUM & Jalankan Peta Aksi\nBerbasis Risiko Bersama (SRLG)", fontsize=8.4
    )
    lc_quant = draw_rect(
        ax, 2.65, 2.08, 3.54, 0.66,
        "Kuantisasi Bobot ke N Kelompok Hash\n(Perubahan Minimal)", fontsize=8.4
    )

    # Row 7 (y = 1.15): Decision mapping changed -> Actuator PCC / Keep -> Decision log
    lc_dec_map = draw_diamond(
        ax, 2.65, 1.16, 2.36, 0.74,
        "Pemetaan Hash\nBerubah?", fontsize=8.3
    )
    lc_pcc = draw_rect(
        ax, 5.82, 1.40, 3.10, 0.44,
        "Perbarui Pemetaan PCC melalui API-SSL*", fontsize=8.1
    )
    lc_keep_map = draw_rect(
        ax, 5.82, 0.80, 3.10, 0.36,
        "Pertahankan Pemetaan", fontsize=8.2
    )
    lc_log = draw_para(
        ax, 8.85, 1.10, 1.98, 0.58,
        "Pencatatan Log\nKeputusan", slant=0.14, fontsize=8.2
    )

    # ------------------------------------------------------------------
    # LOOP LAMBAT (RIGHT) NODES — evenly spaced vertical rhythm
    # ------------------------------------------------------------------
    # Row 1-2 (y = 6.56): Acquire traffic, capacity, stock, arrival rate
    ll_data = draw_para(
        ax, 13.02, 6.56, 3.86, 0.74,
        "Pengambilan Data Beban Trafik, Kapasitas,\nStok Koneksi, dan Laju Koneksi Baru",
        slant=0.17, fontsize=8.3
    )

    # Row 3 (y = 5.44): Estimate connection lifetime & operational parameters
    ll_est = draw_rect(
        ax, 13.02, 5.44, 3.96, 0.68,
        "Estimasi Umur Koneksi dan\nParameter Operasional", fontsize=8.5
    )

    # Row 4 (y = 4.28): Headroom calculation (INSIDE thick box)
    ll_head = draw_rect(
        ax, 13.02, 4.28, 3.96, 0.70,
        "Perhitungan Headroom Kapasitas", fontsize=8.6
    )

    # Row 5 (y = 3.18): Adaptive threshold calculation (INSIDE thick box)
    ll_thr = draw_rect(
        ax, 13.02, 3.18, 3.96, 0.78,
        "Penentuan Ambang Evakuasi & Pemulihan\nAdaptif Berdasarkan Fungsi Objektif",
        fontsize=8.4
    )

    # Row 6 (y = 1.96): Send active thresholds to fast loop (OUTSIDE thick box)
    ll_send = draw_para(
        ax, 13.02, 1.96, 3.86, 0.74,
        "Pengiriman Nilai Ambang Aktif ke Proses\nPengambilan Keputusan Loop Cepat",
        slant=0.17, fontsize=8.2
    )

    # ------------------------------------------------------------------
    # THICK DASHED BOUNDING BOX — RESEARCH CONTRIBUTION (NO LABEL ON LINE!)
    # Encloses EXACTLY 4 blocks across both loops:
    #   1) Perhitungan Headroom Kapasitas (ll_head)
    #   2) Penentuan Ambang Evakuasi & Pemulihan Adaptif (ll_thr)
    #   3) Perbandingan Akumulasi Bukti CUSUM dengan Ambang Aktif (lc_cmp)
    #   4) Status Jalur Berubah? (lc_dec_st)
    # ------------------------------------------------------------------
    contrib_box = Rectangle(
        (5.96, 2.62), 9.24, 2.18,
        facecolor="none", edgecolor=FG, linewidth=2.7,
        linestyle=(0, (7, 4)), zorder=6
    )
    ax.add_patch(contrib_box)

    # ------------------------------------------------------------------
    # ARROWS — LOOP CEPAT
    # ------------------------------------------------------------------
    # Start -> Probe (straight down)
    draw_ortho_arrow(ax, [lc_start["bottom"], lc_probe["top"]])

    # Start -> Slow Loop Data (parallel launch across top Row 1 -> down into LL-1 top)
    draw_ortho_arrow(ax, [lc_start["right"], (ll_data["cx"], lc_start["cy"]), ll_data["top"]])
    ax.text(8.25, 7.42, "Berjalan paralel", ha="center", va="bottom", fontsize=7.9, style="italic", color=FG)

    # Probe -> JSONL -> LLR (horizontal)
    draw_ortho_arrow(ax, [(lc_probe["right"][0] + 0.01, lc_probe["cy"]), lc_jsonl["left"]])
    draw_ortho_arrow(ax, [lc_jsonl["right"], lc_llr["left"]])

    # LLR -> CUSUM -> Compare -> Decision Status (single straight vertical spine x=8.00!)
    draw_ortho_arrow(ax, [lc_llr["bottom"], lc_cusum["top"]])
    draw_ortho_arrow(ax, [lc_cusum["bottom"], lc_cmp["top"]])
    draw_ortho_arrow(ax, [lc_cmp["bottom"], lc_dec_st["top"]])

    # Decision Status --(Tidak)--> Keep Status
    draw_ortho_arrow(ax, [lc_dec_st["left"], lc_keep_st["right"]])
    ax.text(5.46, 3.29, "Tidak", ha="center", va="bottom", fontsize=8.3, fontweight="bold", color=FG)

    # Decision Status --(Ya)--> SRLG
    draw_ortho_arrow(ax, [lc_dec_st["bottom"], lc_srlg["top"]])
    ax.text(8.16, 2.52, "Ya", ha="left", va="center", fontsize=8.3, fontweight="bold", color=FG)

    # SRLG -> Quantization (straight left)
    draw_ortho_arrow(ax, [lc_srlg["left"], lc_quant["right"]])

    # Quantization -> Decision Mapping Changed (straight down on x=2.65!)
    draw_ortho_arrow(ax, [lc_quant["bottom"], lc_dec_map["top"]])

    # Decision Mapping Changed --(Ya)--> Update PCC
    draw_ortho_arrow(ax, [lc_dec_map["right"], (4.04, lc_dec_map["cy"]), (4.04, lc_pcc["cy"]), lc_pcc["left"]])
    ax.text(3.92, 1.44, "Ya", ha="center", va="bottom", fontsize=8.1, fontweight="bold", color=FG)

    # Decision Mapping Changed --(Tidak)--> Keep Mapping (clean single elbow at y=0.80!)
    draw_ortho_arrow(ax, [lc_dec_map["bottom"], (lc_dec_map["cx"], lc_keep_map["cy"]), lc_keep_map["left"]])
    ax.text(3.48, 0.85, "Tidak", ha="center", va="bottom", fontsize=8.1, fontweight="bold", color=FG)

    # Update PCC & Keep Mapping -> Log Keputusan
    draw_ortho_arrow(ax, [lc_pcc["right"], (7.58, lc_pcc["cy"]), (7.58, lc_log["cy"]), (lc_log["left"][0] + 0.02, lc_log["cy"])])
    ax.plot(
        [lc_keep_map["right"][0], 7.58, 7.58],
        [lc_keep_map["cy"], lc_keep_map["cy"], lc_log["cy"]],
        color=FG, linewidth=1.15, zorder=3
    )

    # Return loop for Loop Cepat: Keep Status & Log Keputusan -> rail x=0.58 -> Probe left
    ax.plot(
        [lc_keep_st["left"][0], 0.58],
        [lc_keep_st["cy"], lc_keep_st["cy"]],
        color=FG, linewidth=1.15, zorder=3
    )
    draw_ortho_arrow(
        ax,
        [
            lc_log["bottom"],
            (lc_log["cx"], 0.52),
            (0.58, 0.52),
            (0.58, lc_probe["cy"]),
            (lc_probe["left"][0] - 0.01, lc_probe["cy"]),
        ]
    )
    ax.text(
        0.43, 4.72, "Siklus berikutnya (±6 detik)",
        ha="center", va="center", rotation=90, fontsize=7.9, style="italic", color=FG
    )

    # ------------------------------------------------------------------
    # ARROWS — LOOP LAMBAT & INTER-LOOP FEEDBACK
    # ------------------------------------------------------------------
    draw_ortho_arrow(ax, [ll_data["bottom"], ll_est["top"]])
    draw_ortho_arrow(ax, [ll_est["bottom"], ll_head["top"]])
    draw_ortho_arrow(ax, [ll_head["bottom"], ll_thr["top"]])
    draw_ortho_arrow(ax, [ll_thr["bottom"], ll_send["top"]])

    # Inter-loop arrow: Send active thresholds -> Compare CUSUM (middle corridor x = 10.40)
    draw_ortho_arrow(
        ax,
        [
            ll_send["left"],
            (10.40, ll_send["cy"]),
            (10.40, lc_cmp["cy"]),
            lc_cmp["right"],
        ]
    )

    # Slow loop return arrow: Send bottom -> y=0.92 -> right rail x=15.46 -> up to ll_data right
    draw_ortho_arrow(
        ax,
        [
            ll_send["bottom"],
            (ll_send["cx"], 0.92),
            (15.46, 0.92),
            (15.46, ll_data["cy"]),
            (ll_data["right"][0] + 0.01, ll_data["cy"]),
        ]
    )
    ax.text(
        15.59, 3.80, "Siklus berikutnya (2 menit)",
        ha="center", va="center", rotation=270, fontsize=7.9, style="italic", color=FG
    )

    # ------------------------------------------------------------------
    # FOOTNOTE (Actuator NAT commitment explanation)
    # ------------------------------------------------------------------
    ax.text(
        8.0, 0.19,
        "*Keterangan: PCC MikroTik berperan sebagai aktuator implementasi. Perubahan pemetaan PCC hanya berlaku untuk koneksi baru, sedangkan koneksi lama tetap pada gateway awal (tambatan NAT).",
        ha="center", va="center", fontsize=8.1, style="italic", color=FG
    )

    plt.subplots_adjust(left=0, right=1, top=1, bottom=0)
    fig.savefig(OUT_PNG, dpi=300, facecolor=BG)
    fig.savefig(OUT_SVG, facecolor=BG)
    plt.close(fig)
    print(f"Saved PNG ({OUT_PNG.stat().st_size:,} bytes) and SVG ({OUT_SVG.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
