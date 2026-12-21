# -*- coding: utf-8 -*-
"""Generate two crisp 300-DPI charts styled to match Slides 9-10 of
presentasi_ppt/kasmil_papalia_proposal.pptx:
1. chart_histeresis_asimetris_konsep.png  (Slide 11 — Illustrative concept)
2. chart_bukti_pra_penelitian_adaptif.png (Slide 12 — Preliminary data, Subbab 1.1 & 2.5.4)
"""
import pathlib
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

OUT_DIR = pathlib.Path(__file__).resolve().parent / "assets_kasmil"
OUT_DIR.mkdir(parents=True, exist_ok=True)

NAVY = "#10283C"
NAVY_MID = "#004AAD"
TEAL = "#004AAD"
TEAL_DARK = "#004AAD"
TEAL_BG = "#EEF5FF"
RED = "#C62828"
RED_BG = "#FEF2F2"
AMBER = "#B45309"
AMBER_BG = "#FFF7E6"
BLUE = "#004AAD"
ORANGE = "#FBA319"
SLATE = "#475569"
GRID = "#E2E8F0"
BORDER = "#D2DEE4"
BG = "#FFFFFF"

plt.rcParams["font.family"] = "sans-serif"
plt.rcParams["font.sans-serif"] = ["Arimo", "Arial", "Segoe UI", "DejaVu Sans"]
plt.rcParams["mathtext.fontset"] = "dejavusans"
plt.rcParams["axes.unicode_minus"] = False


def make_concept_chart():
    """Slide 11 chart: Two-sided CUSUM accumulation + asymmetric hysteresis thresholds."""
    fig = plt.figure(figsize=(9.8, 3.85), dpi=300, facecolor=BG)
    gs = fig.add_gridspec(2, 1, height_ratios=[0.22, 1.0], hspace=0.12)
    ax_top = fig.add_subplot(gs[0])
    ax = fig.add_subplot(gs[1], sharex=ax_top)

    # Discrete probe cycles k = 0..38 (Delta t ~ 6 s)
    k = np.arange(0, 39)

    # Synthetic illustrative LLR trajectory:
    # 0..4: healthy (-1.0)
    # 5..6: short 15s transient (+1.5, +1.2) -> S_down rises to 2.7 (< h_down=4.0), then decays -> NO flapping!
    # 7..10: healthy (-1.2)
    # 11..14: real degradation (+1.4, +1.5, +1.6) -> S_down crosses h_down=4.0 at k=13 -> EVACUATE & RESET
    # 14..18: still degraded (+1.2) -> S_up stays 0
    # 19..20: brief false blip recovery (-1.8, -1.6) -> S_up reaches 3.4 (< h_up=9.0)
    # 21..23: relapse (+1.5, +1.4, +1.2) -> S_up drops back to 0 -> NO premature recovery!
    # 24..32: genuine recovery (-1.4 each cycle) -> S_up climbs steadily, crosses h_up=9.0 at k=31 -> RECOVER & RESET
    # 33..38: healthy (-1.2)
    llr = np.array([
        -1.0, -1.0, -1.0, -1.0, -1.0,
        +1.5, +1.2,
        -1.2, -1.2, -1.2, -1.2,
        +1.5, +1.5, +1.6,
        +1.2, +1.3, +1.2, +1.1, +1.2,
        -1.8, -1.7,
        +1.5, +1.4, +1.2,
        -1.4, -1.4, -1.4, -1.4, -1.4, -1.4, -1.4, -1.4,
        -1.2, -1.2, -1.2, -1.2, -1.2, -1.2, -1.2,
    ])

    h_down = 4.0
    h_up = 9.5

    s_down = np.zeros_like(llr)
    s_up = np.zeros_like(llr)
    state = np.zeros(len(k), dtype=int)  # 0=SEHAT, 1=DIEVAKUASI
    cur_state = 0
    evac_k = None
    rec_k = None

    for i in range(1, len(k)):
        if cur_state == 0:
            s_down[i] = max(0.0, s_down[i - 1] + llr[i])
            s_up[i] = 0.0
            if s_down[i] >= h_down:
                evac_k = i
                cur_state = 1
        else:
            s_up[i] = max(0.0, s_up[i - 1] - llr[i])
            s_down[i] = 0.0
            if s_up[i] >= h_up:
                rec_k = i
                cur_state = 0
        state[i] = cur_state

    # Plot top status strip
    ax_top.set_facecolor(BG)
    ax_top.set_xlim(0, 38)
    ax_top.set_ylim(0, 1)
    ax_top.axis("off")

    # Segments: SEHAT [0..evac_k], DIEVAKUASI [evac_k..rec_k], SEHAT [rec_k..38]
    segs = [
        (0, evac_k, TEAL_BG, TEAL_DARK, "Status: SEHAT"),
        (evac_k, rec_k, RED_BG, RED, "Status: DIEVAKUASI (koneksi baru dialihkan)"),
        (rec_k, 38, TEAL_BG, TEAL_DARK, "SEHAT"),
    ]
    for x0, x1, fc, ec, lbl in segs:
        rect = FancyBboxPatch(
            (x0 + 0.12, 0.08), (x1 - x0) - 0.24, 0.84,
            boxstyle="round,pad=0,rounding_size=0.12",
            facecolor=fc, edgecolor=ec, linewidth=1.2
        )
        ax_top.add_patch(rect)
        ax_top.text(
            (x0 + x1) / 2.0, 0.50, lbl,
            ha="center", va="center", fontsize=8.8, fontweight="bold", color=ec
        )

    # Highlight regions on main plot
    ax.set_facecolor(BG)
    ax.axvspan(4.5, 6.8, color=AMBER_BG, alpha=0.9, zorder=0)
    ax.axvspan(10.5, 13.5, color=RED_BG, alpha=0.55, zorder=0)
    ax.axvspan(18.5, 22.8, color=AMBER_BG, alpha=0.9, zorder=0)

    # Shaded hysteresis buffer band between h_down and h_up
    ax.axhspan(h_down, h_up, color="#F1F5F9", alpha=0.65, zorder=0)
    ax.text(
        37.6, 7.15,
        "Zona Asimetri (h\u2191 > h\u2193)\nPemulihan butuh bukti lebih kuat",
        fontsize=8.2, color=SLATE, va="center", ha="right", style="italic", zorder=2
    )

    # Threshold lines
    ax.axhline(h_down, color=RED, linestyle="--", linewidth=1.6, zorder=2)
    ax.axhline(h_up, color=TEAL, linestyle="--", linewidth=1.6, zorder=2)
    ax.text(37.6, h_down + 0.30, "Ambang Evakuasi  $h^{\\downarrow}$ (rendah)", color=RED,
            fontsize=8.6, fontweight="bold", ha="right", va="bottom", zorder=4)
    ax.text(19.5, h_up + 0.32, "Ambang Pemulihan  $h^{\\uparrow}$ (lebih tinggi)", color=TEAL_DARK,
            fontsize=8.6, fontweight="bold", ha="center", va="bottom", zorder=4)

    # Curves (split at reset points so vertical drop looks crisp)
    ax.plot(k[:evac_k + 1], s_down[:evac_k + 1], color=RED, linewidth=2.4,
            marker="o", markersize=3.2, label="$S_k^{\\downarrow}$ (bukti degradasi)", zorder=4)
    ax.plot([evac_k, evac_k], [s_down[evac_k], 0], color=RED, linewidth=1.2, linestyle=":", zorder=3)

    ax.plot(k[evac_k:rec_k + 1], s_up[evac_k:rec_k + 1], color=TEAL, linewidth=2.4,
            marker="s", markersize=3.2, label="$S_k^{\\uparrow}$ (bukti pemulihan)", zorder=4)
    ax.plot([rec_k, rec_k], [s_up[rec_k], 0], color=TEAL, linewidth=1.2, linestyle=":", zorder=3)
    ax.plot(k[rec_k:], s_down[rec_k:], color=RED, linewidth=1.8, alpha=0.45, zorder=3)

    # Event markers
    ax.scatter([evac_k], [s_down[evac_k]], color=RED, s=70, zorder=6, edgecolor=BG, linewidth=1.2)
    ax.scatter([rec_k], [s_up[rec_k]], color=TEAL, s=70, zorder=6, edgecolor=BG, linewidth=1.2)

    # Crisp annotations
    ax.annotate(
        "Transien 15 dtk\ndiabaikan (S\u2193 < h\u2193)",
        xy=(6, s_down[6]), xytext=(5.5, 6.2),
        fontsize=8.0, fontweight="bold", color=AMBER, ha="center",
        arrowprops=dict(arrowstyle="->", color=AMBER, lw=1.2),
        bbox=dict(boxstyle="round,pad=0.25", fc=BG, ec=AMBER, lw=0.9),
        zorder=7
    )
    ax.annotate(
        "Evakuasi cepat\n& reset CUSUM",
        xy=(evac_k, s_down[evac_k]), xytext=(evac_k + 2.7, 6.4),
        fontsize=8.2, fontweight="bold", color=RED, ha="center",
        arrowprops=dict(arrowstyle="->", color=RED, lw=1.3),
        bbox=dict(boxstyle="round,pad=0.25", fc=RED_BG, ec=RED, lw=0.9),
        zorder=7
    )
    ax.annotate(
        "Pulih sesaat ditahan\n(S\u2191 < h\u2191 \u2192 cegah flapping)",
        xy=(20, s_up[20]), xytext=(21.8, 6.6),
        fontsize=8.0, fontweight="bold", color=AMBER, ha="center",
        arrowprops=dict(arrowstyle="->", color=AMBER, lw=1.2),
        bbox=dict(boxstyle="round,pad=0.25", fc=BG, ec=AMBER, lw=0.9),
        zorder=7
    )
    ax.annotate(
        "Pulih stabil\n& reset CUSUM",
        xy=(rec_k, s_up[rec_k]), xytext=(34.4, 11.2),
        fontsize=8.2, fontweight="bold", color=TEAL_DARK, ha="center",
        arrowprops=dict(arrowstyle="->", color=TEAL_DARK, lw=1.3),
        bbox=dict(boxstyle="round,pad=0.25", fc=TEAL_BG, ec=TEAL, lw=0.9),
        zorder=7
    )

    ax.set_xlim(0, 38)
    ax.set_ylim(-0.4, 12.6)
    ax.set_xlabel("Siklus Pengamatan $k$ ($\\Delta t \\approx 6$ detik)  \u2014  [Ilustrasi Konsep]",
                  fontsize=8.8, color=SLATE, labelpad=4)
    ax.set_ylabel("Statistik CUSUM", fontsize=9.0, fontweight="bold", color=NAVY)
    ax.grid(axis="y", color=GRID, linewidth=0.7, zorder=0)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_color(BORDER)
    ax.spines["bottom"].set_color(BORDER)
    ax.tick_params(colors=SLATE, labelsize=8.3)
    ax.legend(
        loc="upper left", frameon=True, facecolor=BG, edgecolor=BORDER,
        fontsize=8.3, ncol=2, borderpad=0.35, handlelength=1.8
    )

    plt.subplots_adjust(left=0.075, right=0.985, top=0.96, bottom=0.145)
    out = OUT_DIR / "chart_histeresis_asimetris_konsep.png"
    fig.savefig(out, dpi=300, facecolor=BG)
    plt.close(fig)
    print(f"Saved: {out} ({out.stat().st_size:,} bytes)")


def make_preliminary_data_chart():
    """Slide 12 chart: Preliminary empirical proof (13 Nov vs 25 Nov) why static ratio fails."""
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(8.4, 5.55), dpi=300, facecolor=BG)

    # --- Subplot 1: Sesi 13 Nov (Degradasi Nyata Starlink) ---
    labels1 = [
        "PCC Statis\n(1:1:1)",
        "k-Sampel\nBerturut",
        "CUSUM\nSimetris (1\u00d7)",
        "CUSUM\nAsimetris (4\u00d7)",
    ]
    e_13 = [6.62, 6.24, 1.53, 0.18]
    f_lbls = ["0/jam\n(buta)", "55/jam\n(flapping)", "16,9/jam", "1,6/jam"]
    colors1 = ["#94A3B8", RED, ORANGE, BLUE]

    x1 = np.arange(len(labels1))
    bars1 = ax1.bar(x1, e_13, width=0.58, color=colors1, edgecolor="none", zorder=3)
    for bar, val, fl in zip(bars1, e_13, f_lbls):
        ax1.text(
            bar.get_x() + bar.get_width() / 2.0, val + 0.18,
            f"{val:.2f}%".replace(".", ","),
            ha="center", va="bottom", fontsize=9.2, fontweight="bold", color=NAVY
        )
        # Reconfiguration badge below value or above
        y_f = val + 0.72 if val < 5.5 else val - 1.05
        txt_c = BG if val >= 5.5 else SLATE
        ax1.text(
            bar.get_x() + bar.get_width() / 2.0, y_f,
            f"F: {fl}",
            ha="center", va="bottom" if val < 5.5 else "top",
            fontsize=7.0, fontweight="bold" if val >= 5.5 else "normal",
            color=txt_c, linespacing=1.15
        )

    ax1.set_title("A. Sesi 13 Nov (Degradasi Nyata)\nAsimetri 4\u00d7 Sangat Efektif",
                  fontsize=10.2, fontweight="bold", color=NAVY, pad=10)
    ax1.set_ylabel("Paparan Jalur Buruk E (%)", fontsize=9.2, fontweight="bold", color=NAVY)
    ax1.set_xticks(x1)
    ax1.set_xticklabels(labels1, fontsize=8.3, color=NAVY)
    ax1.set_ylim(0, 8.1)
    ax1.grid(axis="y", color=GRID, linewidth=0.8, zorder=0)
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)
    ax1.spines["left"].set_color(BORDER)
    ax1.spines["bottom"].set_color(BORDER)
    ax1.tick_params(axis="y", colors=SLATE, labelsize=8.4)

    # --- Subplot 2: Sesi 25 Nov (Episode Singkat, median ~4 dtk) ---
    labels2 = ["Simetris\n(1\u00d7)", "Asimetris\n(4\u00d7)", "Asimetris\n(8\u00d7)"]
    e_25 = [1.69, 1.60, 1.52]
    u_25 = [3.2, 12.0, 21.0]

    x2 = np.arange(len(labels2))
    w = 0.34
    b_e = ax2.bar(x2 - w / 2, e_25, width=w, color=BLUE, label="Paparan E (%)", zorder=3)
    b_u = ax2.bar(x2 + w / 2, u_25, width=w, color=RED, label="Kapasitas Tertahan U (%)", zorder=3)

    for bar, val in zip(b_e, e_25):
        ax2.text(
            bar.get_x() + bar.get_width() / 2.0, val + 0.45,
            f"{val:.2f}%".replace(".", ","),
            ha="center", va="bottom", fontsize=8.4, fontweight="bold", color=BLUE
        )
    for bar, val in zip(b_u, u_25):
        ax2.text(
            bar.get_x() + bar.get_width() / 2.0, val + 0.45,
            f"{val:.1f}%".replace(".", ","),
            ha="center", va="bottom", fontsize=8.8, fontweight="bold", color=RED
        )

    ax2.annotate(
        "U melonjak 6,5\u00d7\n(E hanya turun 0,17%)",
        xy=(2 + w / 2, 21.0), xytext=(0.95, 19.8),
        fontsize=8.2, fontweight="bold", color=RED, ha="center",
        arrowprops=dict(arrowstyle="->", color=RED, lw=1.3),
        bbox=dict(boxstyle="round,pad=0.3", fc=RED_BG, ec=RED, lw=0.9),
        zorder=6
    )

    ax2.set_title("B. Sesi 25 Nov (Episode Singkat ~4 dtk)\nAsimetri Tetap Boros Kapasitas Sehat",
                  fontsize=10.2, fontweight="bold", color=NAVY, pad=10)
    ax2.set_ylabel("Persentase (%)", fontsize=9.2, fontweight="bold", color=NAVY)
    ax2.set_xticks(x2)
    ax2.set_xticklabels(labels2, fontsize=8.5, color=NAVY)
    ax2.set_ylim(0, 25.5)
    ax2.grid(axis="y", color=GRID, linewidth=0.8, zorder=0)
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)
    ax2.spines["left"].set_color(BORDER)
    ax2.spines["bottom"].set_color(BORDER)
    ax2.tick_params(axis="y", colors=SLATE, labelsize=8.4)
    ax2.legend(loc="upper left", frameon=True, facecolor=BG, edgecolor=BORDER, fontsize=8.0)

    fig.suptitle(
        "[Data Studi Pendahuluan \u2014 Proposal Subbab 1.1 & 2.5.4]",
        y=0.032, fontsize=8.4, color=SLATE, style="italic"
    )
    plt.subplots_adjust(left=0.095, right=0.98, top=0.88, bottom=0.14, wspace=0.24)
    out = OUT_DIR / "chart_bukti_pra_penelitian_adaptif.png"
    fig.savefig(out, dpi=300, facecolor=BG)
    plt.close(fig)
    print(f"Saved: {out} ({out.stat().st_size:,} bytes)")


if __name__ == "__main__":
    make_concept_chart()
    make_preliminary_data_chart()
