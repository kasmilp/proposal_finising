# -*- coding: utf-8 -*-
"""Generate two 300-DPI real-data charts for Slide 13 (Studi Kasus Data Sampel Nyata)
from the actual 13 November 2026 Starlink A recording (ether1-ISP-A, 1,301 cycles,
05:04:30 - 07:17:12 WITA) using exact Tabel 5 & Tabel 6 parameters:
  l(11) = +3.63, l(other) = -0.288, h_down = 12.0, h_up_sym = 12.0, h_up_asy = 48.0.

Styled in the exact Slide 1-12 UNHAS Royal Blue (#004AAD) + Warm Orange (#FBA319) theme.
"""
import json
import pathlib
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

OUT_DIR = pathlib.Path(__file__).resolve().parent / "assets_kasmil"
OUT_DIR.mkdir(parents=True, exist_ok=True)
JSON_PATH = pathlib.Path(
    r"C:\Users\kasmi\.gemini\antigravity\brain\77f85ab4-cd56-4289-b29a-8710bd848853\scratch\real_case_13nov.json"
)

BLUE = "#004AAD"
BLUE_BG = "#EEF5FF"
ORANGE = "#FBA319"
ORANGE_DARK = "#B45309"
ORANGE_BG = "#FFF7E6"
RED = "#C62828"
RED_BG = "#FEF2F2"
NAVY = "#10283C"
SLATE = "#475569"
GRID = "#E2E8F0"
BORDER = "#D2DEE4"
BG = "#FFFFFF"

plt.rcParams["font.family"] = "sans-serif"
plt.rcParams["font.sans-serif"] = ["Arimo", "Arial", "DejaVu Sans"]
plt.rcParams["mathtext.fontset"] = "dejavusans"
plt.rcParams["axes.unicode_minus"] = False


def load_data():
    return json.loads(JSON_PATH.read_text(encoding="utf-8"))["tr"]


def make_zoomed_sample_chart(tr):
    """Left-panel chart: Exact cycles k=5..17 (05:05:00 - 05:06:12 WITA) showing
    real S_down accumulation vs k-consecutive flapping on the identical real probes."""
    sub = tr[5:18]  # 13 cycles: k=5..17
    ks = [r["idx"] for r in sub]
    times = [r["tstr"][3:] for r in sub]  # MM:SS
    pats = [r["pat"] for r in sub]
    sks = [r["sk"] for r in sub]
    sas = [r["sa"] for r in sub]

    # Pre-reset S_down values (showing 13.08 at k=15 clearly, then reset 0 at k=16..17)
    sds = [r["sd_a"] for r in sub]

    fig = plt.figure(figsize=(9.8, 4.45), dpi=300, facecolor=BG)
    gs = fig.add_gridspec(3, 1, height_ratios=[1.55, 0.34, 0.34], hspace=0.30)
    ax = fig.add_subplot(gs[0])
    ax_k = fig.add_subplot(gs[1], sharex=ax)
    ax_a = fig.add_subplot(gs[2], sharex=ax)

    x = np.arange(len(ks))

    # Shade pattern-11 cycles softly
    for i, pat in enumerate(pats):
        if pat == "11":
            ax.axvspan(i - 0.38, i + 0.38, color=RED_BG, alpha=0.85, zorder=0)

    # Threshold line h_down = 12.0
    ax.axhline(12.0, color=RED, linestyle="--", linewidth=1.6, zorder=2)
    ax.text(0.05, 12.35, "Ambang Evakuasi  $h^{\\downarrow} = 12,0$",
            color=RED, fontsize=8.6, fontweight="bold", ha="left", va="bottom", zorder=4)

    # Plot S_down up to k=15 (idx 10 in sub), then strictly vertical reset drop to 0
    ev_pos = 10  # k=15
    ax.plot(x[:ev_pos + 1], sds[:ev_pos + 1], color=BLUE, linewidth=2.5,
            marker="o", markersize=5.0, zorder=4, label="Statistik $S_k^{\\downarrow}$ (data nyata)")
    ax.plot([ev_pos, ev_pos], [sds[ev_pos], 0.0], color=RED, linestyle=":", linewidth=1.6, zorder=3)
    ax.plot(x[ev_pos + 1:], [0.0, 0.0], color=BLUE, linewidth=1.8, linestyle="--", alpha=0.55, zorder=3)
    ax.scatter([ev_pos], [sds[ev_pos]], color=RED, s=85, zorder=6, edgecolor=BG, linewidth=1.4)

    # Value labels on key points (cleanly offset from blue line)
    key_pts = [
        (1.62, 4.55, "+3,63", NAVY),
        (2.62, 8.20, "7,26", NAVY),
        (4.0, 9.45, "10,89", NAVY),
        (9.0, 7.95, "9,45", BLUE),
        (10.0, 14.05, "13,08", RED),
    ]
    for xi, yi, txt, col in key_pts:
        ax.text(xi, yi, txt, ha="center", va="center", fontsize=8.0, fontweight="bold", color=col, zorder=6)

    # Callout: memory preserved during k=10..14
    ax.annotate(
        "5 siklus normal (00/01):\nbukti hanya susut -0,288/siklus\n(memori TIDAK di-reset ke 0)",
        xy=(6.5, 10.1), xytext=(6.6, 4.3),
        fontsize=7.8, fontweight="bold", color=BLUE, ha="center",
        arrowprops=dict(arrowstyle="->", color=BLUE, lw=1.2),
        bbox=dict(boxstyle="round,pad=0.28", fc=BLUE_BG, ec=BLUE, lw=0.9),
        zorder=7
    )
    ax.annotate(
        "k=15 (05:06:00)\nEVAKUASI BERSIH\n& reset CUSUM",
        xy=(ev_pos, 13.08), xytext=(11.15, 7.8),
        fontsize=7.8, fontweight="bold", color=RED, ha="center",
        arrowprops=dict(arrowstyle="->", color=RED, lw=1.3),
        bbox=dict(boxstyle="round,pad=0.28", fc=RED_BG, ec=RED, lw=0.95),
        zorder=7
    )

    ax.set_ylabel("$S_k^{\\downarrow}$ (nat)", fontsize=9.0, fontweight="bold", color=NAVY)
    ax.set_ylim(-0.6, 15.2)
    ax.set_xlim(-0.55, len(ks) - 0.45)
    ax.grid(axis="y", color=GRID, linewidth=0.75, zorder=0)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_color(BORDER)
    ax.spines["bottom"].set_color(BORDER)
    ax.tick_params(axis="x", labelbottom=False)
    ax.tick_params(axis="y", colors=SLATE, labelsize=8.2)
    ax.set_title("Akumulasi Bukti Nyata Starlink A (13 Nov 2026 · 05:05:00 – 05:06:12 WITA)",
                 fontsize=9.8, fontweight="bold", color=NAVY, pad=6)

    # Helper to draw crisp status bar strip
    def draw_status_strip(ax_s, states, label, ev_color, ok_color, ok_bg, note_txt, note_col):
        ax_s.set_facecolor(BG)
        ax_s.set_ylim(0, 1)
        ax_s.set_yticks([])
        for sp in ("top", "right", "left", "bottom"):
            ax_s.spines[sp].set_visible(False)
        for i, st in enumerate(states):
            fc = RED_BG if st == 1 else ok_bg
            ec = ev_color if st == 1 else ok_color
            lbl = "EVAK" if st == 1 else "OK"
            rect = FancyBboxPatch(
                (i - 0.43, 0.14), 0.86, 0.72,
                boxstyle="round,pad=0,rounding_size=0.12",
                facecolor=fc, edgecolor=ec, linewidth=1.1
            )
            ax_s.add_patch(rect)
            ax_s.text(i, 0.50, lbl, ha="center", va="center",
                      fontsize=7.0, fontweight="bold", color=ec)
        ax_s.text(-0.62, 0.50, label, ha="right", va="center",
                  fontsize=8.0, fontweight="bold", color=NAVY)
        ax_s.text(len(states) - 0.42, 0.50, note_txt, ha="left", va="center",
                  fontsize=7.6, fontweight="bold", color=note_col)

    draw_status_strip(ax_k, sks, "k-Sampel\n(k = 3)", RED, SLATE, "#F1F5F9", "  3x flip/1 mnt!", RED)
    ax_k.tick_params(axis="x", bottom=False, labelbottom=False)

    draw_status_strip(ax_a, sas, "Usulan\n(CUSUM)", RED, BLUE, BLUE_BG, "  1x bersih!", BLUE)
    ax_a.set_xticks(x)
    ax_a.set_xticklabels([f"k={k}\n({p})" for k, p in zip(ks, pats)], fontsize=7.6, color=NAVY)
    ax_a.tick_params(axis="x", length=0, pad=3)

    plt.subplots_adjust(left=0.115, right=0.885, top=0.92, bottom=0.12)
    out = OUT_DIR / "chart_studi_kasus_sampel_nyata.png"
    fig.savefig(out, dpi=300, facecolor=BG)
    plt.close(fig)
    print(f"Saved: {out} ({out.stat().st_size:,} bytes)")


def make_full_session_comparison(tr):
    """Right-panel chart: Full 2.17-hour real 13 Nov recording (1,301 cycles) comparing
    raw pattern-11 events against Scenario B (42 flips), Scenario C (12 flips), and
    Scenario D Asymmetric (2 flips)."""
    n = len(tr)
    t_min = np.arange(n) * 6.0 / 60.0  # minutes from 05:04:30 WITA (~0..130 min)
    bad11 = np.array([1 if r["pat"] == "11" else 0 for r in tr])
    sk = np.array([r["sk"] for r in tr])
    ss = np.array([r["ss"] for r in tr])
    sa = np.array([r["sa"] for r in tr])

    fig, axes = plt.subplots(4, 1, figsize=(6.9, 5.15), dpi=300, sharex=True, facecolor=BG)
    tracks = [
        (axes[0], bad11, "Pola 11 Nyata\n(112 siklus)", SLATE, "#CBD5E1", False),
        (axes[1], sk, "Skenario B\nk-Sampel (k=3)", RED, RED_BG, True),
        (axes[2], ss, "Skenario C\nCUSUM Simetris", ORANGE_DARK, ORANGE_BG, True),
        (axes[3], sa, "Skenario D\nAsimetris (4x)", BLUE, BLUE_BG, True),
    ]
    badges = [
        ("Data mentah /ping", SLATE, "#F1F5F9"),
        ("42 perubahan (flapping!)", RED, RED_BG),
        ("12 perubahan (pulih prematur)", ORANGE_DARK, ORANGE_BG),
        ("2 perubahan (1x evak, 1x pulih)", BLUE, BLUE_BG),
    ]

    for (ax, arr, ylbl, col, fill_c, is_step), (b_txt, b_col, b_bg) in zip(tracks, badges):
        ax.set_facecolor(BG)
        if not is_step:
            # Vertical spikes for bad11 occurrences
            idxs = np.where(arr == 1)[0]
            ax.vlines(t_min[idxs], 0, 1, color=RED, linewidth=0.95, alpha=0.85)
        else:
            ax.fill_between(t_min, 0, arr, step="post", color=col, alpha=0.22)
            ax.step(t_min, arr, where="post", color=col, linewidth=1.6)
        ax.set_ylim(-0.08, 1.32)
        ax.set_yticks([0, 1])
        ax.set_yticklabels(["OK", "EVAK"] if is_step else ["0", "11"], fontsize=7.2, color=SLATE)
        ax.set_ylabel(ylbl, fontsize=7.8, fontweight="bold", color=NAVY, rotation=0,
                      ha="right", va="center", labelpad=8)
        ax.text(
            0.99, 0.88, b_txt, transform=ax.transAxes,
            ha="right", va="top", fontsize=7.6, fontweight="bold", color=b_col,
            bbox=dict(boxstyle="round,pad=0.22", fc=b_bg, ec=b_col, lw=0.8)
        )
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
        ax.spines["left"].set_color(BORDER)
        ax.spines["bottom"].set_color(BORDER)
        ax.grid(axis="x", color=GRID, linewidth=0.6)

    axes[0].set_title("Rekaman Penuh Starlink A · 13 Nov 2026 (05:04 – 07:17 WITA · 1.301 Siklus)",
                      fontsize=9.2, fontweight="bold", color=NAVY, pad=7)
    axes[3].set_xlabel("Waktu sejak awal sesi (menit)  —  [Data Empiris Pra-Penelitian]",
                       fontsize=8.3, color=SLATE, labelpad=4)
    axes[3].set_xlim(0, t_min[-1])
    axes[3].tick_params(axis="x", colors=SLATE, labelsize=8.0)

    plt.subplots_adjust(left=0.22, right=0.975, top=0.92, bottom=0.11, hspace=0.26)
    out = OUT_DIR / "chart_studi_kasus_full_13nov.png"
    fig.savefig(out, dpi=300, facecolor=BG)
    plt.close(fig)
    print(f"Saved: {out} ({out.stat().st_size:,} bytes)")


if __name__ == "__main__":
    tr = load_data()
    make_zoomed_sample_chart(tr)
    make_full_session_comparison(tr)
