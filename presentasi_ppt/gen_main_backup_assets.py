# -*- coding: utf-8 -*-
"""Generate high-DPI academic visual figures for the 22-slide
Main Presentation (7 slides) + Backup Slides (15 slides) seminar proposal deck.

All empirical numbers strictly match `proposal_baru.docx`.
Illustrative diagrams are explicitly marked as illustrations.
"""
import os
import math
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, Circle, Polygon, Rectangle
from matplotlib import font_manager

OUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets_main_backup")
os.makedirs(OUT_DIR, exist_ok=True)

# ---------------------------------------------------------------------------
# Color Palette (Academic Executive + Semantic Network Colors)
# ---------------------------------------------------------------------------
NAVY      = "#0B1F3A"
NAVY_L    = "#1B365D"
BLUE      = "#1D5B9B"
BLUE_B    = "#2563EB"
BLUE_T    = "#EFF6FF"
TEAL      = "#0F766E"
TEAL_T    = "#F0FDFA"
GREEN     = "#15803D"
GREEN_M   = "#22C55E"
GREEN_T   = "#DCFCE7"
RED       = "#B91C1C"
RED_M     = "#EF4444"
RED_T     = "#FEE2E2"
AMBER     = "#B45309"
AMBER_M   = "#F59E0B"
AMBER_T   = "#FEF3C7"
PURPLE    = "#6D28D9"
PURPLE_T  = "#F3E8FF"
SLATE     = "#475569"
MUTED     = "#64748B"
BORDER    = "#CBD5E1"
BG_SOFT   = "#F8FAFC"
WHITE     = "#FFFFFF"


def pick_font(cands):
    avail = {f.name for f in font_manager.fontManager.ttflist}
    for c in cands:
        if c in avail:
            return c
    return "DejaVu Sans"


FONT = pick_font(["Segoe UI", "Calibri", "Arial", "DejaVu Sans"])
plt.rcParams["font.family"] = FONT
plt.rcParams["axes.edgecolor"] = BORDER
plt.rcParams["axes.linewidth"] = 0.9


def save_fig(fig, name, dpi=240):
    p = os.path.join(OUT_DIR, name)
    fig.savefig(p, dpi=dpi, facecolor=fig.get_facecolor(), bbox_inches="tight", pad_inches=0.04)
    plt.close(fig)
    print("saved", p)


def new_canvas(w, h, bg=WHITE):
    fig, ax = plt.subplots(figsize=(w, h), dpi=240)
    fig.patch.set_facecolor(bg)
    ax.set_facecolor(bg)
    ax.set_xlim(0, w)
    ax.set_ylim(0, h)
    ax.axis("off")
    return fig, ax


def rbox(ax, x, y, w, h, fc=WHITE, ec=BORDER, lw=1.2, r=0.10, ls="-", z=2):
    p = FancyBboxPatch((x, y), w, h, boxstyle=f"round,pad=0,rounding_size={r}",
                       facecolor=fc, edgecolor=ec, linewidth=lw, linestyle=ls, zorder=z)
    ax.add_patch(p)
    return p


def pill(ax, x, y, w, h, text, fc=BLUE, tc=WHITE, fs=8.0, z=6):
    rbox(ax, x, y, w, h, fc=fc, ec="none", lw=0, r=h * 0.45, z=z)
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center",
            fontsize=fs, fontweight="bold", color=tc, zorder=z + 1)


def arr(ax, p1, p2, color=SLATE, lw=1.6, ls="-", double=False, rad=0.0, z=4, ms=12):
    st = "<|-|>" if double else "-|>"
    a = FancyArrowPatch(p1, p2, arrowstyle=st, mutation_scale=ms, color=color,
                        linewidth=lw, linestyle=ls, shrinkA=2, shrinkB=2,
                        connectionstyle=f"arc3,rad={rad}", zorder=z)
    ax.add_patch(a)
    return a


def card(ax, x, y, w, h, head, body, accent=BLUE, fc=WHITE, hs=9.5, bs=7.8,
         hcolor=NAVY, bcolor=SLATE, pad=0.14, center=False, strip=True, z=3, dash=False):
    rbox(ax, x, y, w, h, fc=fc, ec=accent, lw=1.4, r=0.10, ls="--" if dash else "-", z=z)
    if strip:
        rbox(ax, x + 0.03, y + h - 0.08, w - 0.06, 0.055, fc=accent, ec="none", lw=0, r=0.025, z=z + 1)
    cx = x + w / 2 if center else x + pad
    ha = "center" if center else "left"
    ty = y + h - pad - (0.04 if strip else 0.0)
    if head:
        ax.text(cx, ty, head, ha=ha, va="top", fontsize=hs, fontweight="bold",
                color=hcolor, zorder=z + 2)
        ty -= 0.25 * (hs / 9.0)
    if body:
        lines = body if isinstance(body, list) else body.split("\n")
        step = 0.20 * (bs / 7.8)
        for ln in lines:
            if ln:
                ax.text(cx, ty, ln, ha=ha, va="top", fontsize=bs, color=bcolor, zorder=z + 2)
            ty -= step


# ===========================================================================
# 1. Cover Visual (Slide 1 — right panel)
# ===========================================================================
def fig_s1_cover():
    W, H = 5.4, 5.6
    fig, ax = new_canvas(W, H, bg=NAVY)

    # Subtle outer frame
    rbox(ax, 0.12, 0.12, W - 0.24, H - 0.24, fc="#10294C", ec="#2B4C7E", lw=1.2, r=0.18, z=1)
    ax.text(W / 2, H - 0.36, "RINGKASAN ARSITEKTUR KONSEPTUAL", ha="center", va="top",
            fontsize=8.5, fontweight="bold", color="#93C5FD", zorder=3)

    # Top: 3 WAN links
    wans = [
        ("WAN 1 · FO", "IndiHome\nG_FO", "#0F766E", "#CCFBF1", "#134E4A"),
        ("WAN 2 · LEO", "Starlink A\nG_LEO", "#D97706", "#FEF3C7", "#78350F"),
        ("WAN 3 · LEO", "Starlink B\nG_LEO", "#D97706", "#FEF3C7", "#78350F"),
    ]
    bw = 1.48
    xs = [0.34, 1.96, 3.58]
    for (t, s, ec, fc, tc), x in zip(wans, xs):
        rbox(ax, x, 4.18, bw, 0.82, fc=fc, ec=ec, lw=1.5, r=0.10, z=3)
        ax.text(x + bw / 2, 4.86, t, ha="center", va="top", fontsize=8.3, fontweight="bold", color=tc, zorder=4)
        ax.text(x + bw / 2, 4.58, s, ha="center", va="top", fontsize=7.2, color=tc, zorder=4)

    # Arrows WAN -> Decision (drawn behind SRLG badge cleanly)
    arr(ax, (xs[0] + bw / 2, 4.18), (xs[0] + bw / 2, 3.62), color="#93C5FD", lw=1.4, ms=10, z=2)
    arr(ax, (xs[1] + bw / 2, 4.18), (xs[1] + bw / 2, 3.62), color="#93C5FD", lw=1.4, ms=10, z=2)
    arr(ax, (xs[2] + bw / 2, 4.18), (xs[2] + bw / 2, 3.62), color="#93C5FD", lw=1.4, ms=10, z=2)

    # SRLG bracket & clean opaque badge on Starlink A & B
    rbox(ax, 2.02, 3.78, 3.00, 0.30, fc="#1E293B", ec="#FBBF24", lw=1.2, ls="--", r=0.08, z=4)
    ax.text(3.52, 3.93, "SRLG · Risiko Bersama (Cuaca & Konstelasi)", ha="center", va="center",
            fontsize=6.5, fontweight="bold", color="#FDE68A", zorder=5)

    # Middle hero box: KONTRIBUSI UTAMA
    rbox(ax, 0.34, 1.88, W - 0.68, 1.72, fc="#173A6B", ec="#60A5FA", lw=1.8, r=0.14, z=3)
    pill(ax, 1.05, 3.36, 3.30, 0.32, "KONTRIBUSI INTI · LAPISAN KEPUTUSAN", fc="#2563EB", fs=7.5, z=5)

    steps = [
        ("CUSUM\nDua Arah", "#38BDF8"),
        ("Ambang Adaptif\nBerbasis Headroom", "#A78BFA"),
        ("Peta Aksi SRLG &\nRemap Minimal", "#34D399"),
    ]
    sw = 1.40
    sxs = [0.50, 2.00, 3.50]
    for (lbl, col), x in zip(steps, sxs):
        rbox(ax, x, 2.28, sw, 0.88, fc="#0D2444", ec=col, lw=1.4, r=0.10, z=4)
        ax.text(x + sw / 2, 2.72, lbl, ha="center", va="center", fontsize=7.6,
                fontweight="bold", color=WHITE, zorder=5)
    arr(ax, (1.90, 2.72), (2.00, 2.72), color="#93C5FD", lw=1.5, ms=10, z=5)
    arr(ax, (3.40, 2.72), (3.50, 2.72), color="#93C5FD", lw=1.5, ms=10, z=5)

    ax.text(W / 2, 2.08, "Independen terhadap merek perangkat  ·  Loop Cepat (6 s) + Loop Lambat (120 s)",
            ha="center", va="center", fontsize=6.7, color="#BFDBFE", zorder=5)

    # Bottom: Studi Kasus Aktuator
    rbox(ax, 0.34, 0.36, W - 0.68, 1.12, fc="#0D2444", ec="#34D399", lw=1.4, ls="--", r=0.12, z=3)
    pill(ax, 1.25, 1.30, 2.90, 0.28, "STUDI KASUS IMPLEMENTASI & UJI", fc="#059669", fs=7.2, z=5)
    rbox(ax, 0.54, 0.50, 2.15, 0.66, fc="#14325B", ec="#6EE7B7", lw=1.1, r=0.08, z=4)
    ax.text(1.615, 0.94, "PCC RouterOS MikroTik", ha="center", va="center", fontsize=7.8, fontweight="bold", color=WHITE, zorder=5)
    ax.text(1.615, 0.68, "RB1100AHx4 · API-SSL :8729", ha="center", va="center", fontsize=6.6, color="#A7F3D0", zorder=5)

    rbox(ax, 2.85, 0.50, 2.02, 0.66, fc="#14325B", ec="#93C5FD", lw=1.1, r=0.08, z=4)
    ax.text(3.86, 0.94, "Pembanding: nftables", ha="center", va="center", fontsize=7.8, fontweight="bold", color=WHITE, zorder=5)
    ax.text(3.86, 0.68, "Linux jhash · mode bayangan", ha="center", va="center", fontsize=6.6, color="#BFDBFE", zorder=5)

    arr(ax, (2.70, 1.88), (2.70, 1.50), color="#34D399", lw=1.8, ms=12, z=5)
    save_fig(fig, "fig_s1_cover.png")


# ===========================================================================
# 2. Slide 2 — Latar Belakang & Permasalahan (Statis vs Dinamis)
# ===========================================================================
def fig_s2_problem():
    W, H = 12.2, 4.95
    fig, ax = new_canvas(W, H, bg=WHITE)

    # LEFT PANEL: Multi-WAN Heterogeneous Topology & Empirical Pressures
    rbox(ax, 0.08, 0.08, 5.75, 4.78, fc=BG_SOFT, ec=BORDER, lw=1.2, r=0.14, z=1)
    ax.text(0.28, 4.66, "KONDISI LAPANGAN (1 FO + 2 LEO)", ha="left", va="top",
            fontsize=9.1, fontweight="bold", color=NAVY, zorder=3)
    pill(ax, 3.62, 4.46, 2.06, 0.28, "DATA EMPIRIS · STUDI AWAL", fc=GREEN, fs=6.7, z=5)

    # 3 ISP boxes
    card(ax, 0.28, 3.32, 1.70, 0.98, "FO · IndiHome", ["ether3-ISP-C (G_FO)", "Puncak <= 82 Mbps", "Bisa degradasi (57%)*"],
         accent=TEAL, fc=TEAL_T, hs=8.3, bs=6.8, pad=0.10)
    card(ax, 2.12, 3.32, 1.70, 0.98, "LEO · Starlink A", ["ether1-ISP-A (G_LEO)", "Siklus 15 s & hujan", "Fluktuasi cepat"],
         accent=AMBER, fc=AMBER_T, hs=8.3, bs=6.8, pad=0.10)
    card(ax, 3.96, 3.32, 1.70, 0.98, "LEO · Starlink B", ["ether2-ISP-B (G_LEO)", "Siklus 15 s & hujan", "SRLG dgn SL-A"],
         accent=AMBER, fc=AMBER_T, hs=8.3, bs=6.8, pad=0.10)

    # SRLG highlight box (generous width so text fits cleanly inside border)
    rbox(ax, 1.96, 2.80, 3.74, 0.38, fc="#FEF2F2", ec=RED, lw=1.2, ls="--", r=0.08, z=3)
    ax.text(3.83, 2.99, "Korelasi degradasi serentak: 0,64 (0,57–0,78) · 86× peluang dasar",
            ha="center", va="center", fontsize=6.4, fontweight="bold", color=RED, zorder=4)

    # Router & Client
    card(ax, 1.05, 1.48, 3.80, 0.92, "Router Multi-WAN (PCC Per-Koneksi)",
         ["Membagi koneksi baru via hash (rasio eksisting 1:1:1)",
          "NAT/conntrack menambatkan koneksi aktif di jalur awal"],
         accent=NAVY, fc="#EEF2F6", hs=8.6, bs=7.0, center=True, pad=0.10)

    arr(ax, (1.13, 3.32), (2.15, 2.40), color=TEAL, lw=1.5)
    arr(ax, (2.97, 2.80), (2.97, 2.40), color=AMBER, lw=1.5)
    arr(ax, (4.81, 2.80), (3.85, 2.40), color=AMBER, lw=1.5)

    rbox(ax, 0.28, 0.26, 5.38, 0.92, fc=WHITE, ec=BLUE, lw=1.2, r=0.10, z=3)
    ax.text(0.46, 1.04, "Pelanggan RT/RW Net Desa Waeura — Tantangan Kapasitas:",
            ha="left", va="top", fontsize=8.0, fontweight="bold", color=NAVY, zorder=4)
    ax.text(0.46, 0.76, "Rerata beban 110 Mbps, puncak 174 Mbps (> kapasitas FO 82 Mbps).",
            ha="left", va="top", fontsize=7.4, color=RED, fontweight="bold", zorder=4)
    ax.text(0.46, 0.50, "FO saja tidak cukup saat jam sibuk; namun Starlink rawan transien & hujan.",
            ha="left", va="top", fontsize=7.2, color=SLATE, zorder=4)
    arr(ax, (2.95, 1.48), (2.95, 1.18), color=BLUE, lw=1.6)

    # RIGHT PANEL: 2 Failure Modes (Static vs Reactive Dynamic)
    rbox(ax, 6.02, 0.08, 6.10, 4.78, fc=WHITE, ec=BORDER, lw=1.2, r=0.14, z=1)
    ax.text(6.24, 4.66, "DUA AKAR MASALAH LOAD BALANCING EKSISTING", ha="left", va="top",
            fontsize=9.2, fontweight="bold", color=NAVY, zorder=3)
    pill(ax, 10.42, 4.46, 1.54, 0.28, "ILUSTRASI KONSEP", fc=AMBER, fs=6.8, z=5)

    # Problem 1: Static PCC
    rbox(ax, 6.24, 2.46, 5.66, 1.84, fc="#FEF2F2", ec=RED, lw=1.5, r=0.12, z=2)
    pill(ax, 6.40, 3.94, 2.55, 0.28, "1. LOAD BALANCING STATIS (PCC 1:1:1)", fc=RED, fs=7.2, z=4)
    # Mini flow inside box 1
    card(ax, 6.40, 2.66, 1.62, 1.12, "Jalur LEO Buruk", ["Loss / RTT melonjak", "Rasio tetap 1:1:1"],
         accent=RED, fc=WHITE, hs=7.8, bs=6.7, pad=0.08, strip=False, z=3)
    card(ax, 8.26, 2.66, 1.62, 1.12, "Koneksi Baru Masuk", ["1/3 koneksi tetap", "dikirim ke jalur rusak"],
         accent=RED, fc=WHITE, hs=7.8, bs=6.7, pad=0.08, strip=False, z=3)
    card(ax, 10.12, 2.66, 1.62, 1.12, "Dampak ke Klien", ["Paparan E = 6,62%", "(sesi 13 Nov), QoS", "jatuh saat degradasi"],
         accent=RED, fc="#FFF1F2", hs=7.8, bs=6.7, pad=0.08, strip=False, z=3)
    arr(ax, (8.02, 3.22), (8.26, 3.22), color=RED, lw=1.6, ms=10, z=4)
    arr(ax, (9.88, 3.22), (10.12, 3.22), color=RED, lw=1.6, ms=10, z=4)

    # Problem 2: Reactive Dynamic / Heuristic Hysteresis
    rbox(ax, 6.24, 0.28, 5.66, 1.98, fc="#FFFBEB", ec=AMBER, lw=1.5, r=0.12, z=2)
    pill(ax, 6.40, 1.90, 3.45, 0.28, "2. DINAMIS REAKTIF / AMBANG HEURISTIK TETAP", fc=AMBER, fs=7.2, z=4)
    card(ax, 6.40, 0.48, 1.62, 1.24, "Terlalu Sensitif", ["Terpicu transien 15 s", "k-sampel (k=3):", "55 perubahan/jam"],
         accent=AMBER, fc=WHITE, hs=7.8, bs=6.7, pad=0.08, strip=False, z=3)
    card(ax, 8.26, 0.48, 1.62, 1.24, "Pemulihan Terburu", ["Komitmen per-koneksi:", "sesi tertambat di", "jalur belum pulih"],
         accent=AMBER, fc=WHITE, hs=7.8, bs=6.7, pad=0.08, strip=False, z=3)
    card(ax, 10.12, 0.48, 1.62, 1.24, "Terlalu Konservatif", ["Ambang tetap besar:", "kapasitas sehat", "tertahan (U naik)"],
         accent=AMBER, fc="#FEF3C7", hs=7.8, bs=6.7, pad=0.08, strip=False, z=3)
    arr(ax, (8.02, 1.10), (8.26, 1.10), color=AMBER, lw=1.6, ms=10, z=4)
    arr(ax, (9.88, 1.10), (10.12, 1.10), color=AMBER, lw=1.6, ms=10, z=4)

    ax.text(0.28, 0.02, "*Sesi 17–18 Nov 2026: 57% siklus buruk berasal dari jalur FO.",
            ha="left", va="bottom", fontsize=6.4, color=MUTED)
    save_fig(fig, "fig_s2_problem.png")


# ===========================================================================
# 3. Slide 3 — Konsep Metode Usulan (Pure Visual Cause-and-Effect, NO formulas)
# ===========================================================================
def fig_s3_concept():
    W, H = 12.2, 4.85
    fig, ax = new_canvas(W, H, bg=WHITE)

    # Top flow of 4 conceptual stages
    stages = [
        ("1. Akumulasi Bukti\n(CUSUM Dua Arah)", BLUE, BLUE_T,
         ["• Memantau loss & RTT (2 target)",
          "• Bukti degradasi & pemulihan",
          "  diakumulasi terpisah",
          "• Transien 15 s diredam otomatis"]),
        ("2. Histeresis Asimetris\n(Zona Penyangga)", PURPLE, PURPLE_T,
         ["• Evakuasi cepat: lindungi",
          "  koneksi baru dari jalur buruk",
          "• Pemulihan hati-hati: cegah",
          "  komitmen koneksi ke jalur rusak"]),
        ("3. Ambang Adaptif\n(Berbasis Headroom)", AMBER, AMBER_T,
         ["• Ambang tidak statis/tebakan",
          "• Headroom longgar → asimetri",
          "  lebar (keamanan prioritas)",
          "• Headroom sempit → asimetri",
          "  mengecil (cegah antrean FO)"]),
        ("4. Peta Aksi SRLG &\nRemap Minimal", GREEN, GREEN_T,
         ["• Starlink buruk → alihkan ke FO,",
          "  bukan ke Starlink lain (SRLG)",
          "• Ubah seminimal mungkin grup",
          "  hash; sesi aktif tetap utuh"]),
    ]

    bw, bh = 2.74, 2.38
    xs = [0.16, 3.20, 6.24, 9.28]
    for (title, col, fc, lines), x in zip(stages, xs):
        rbox(ax, x, 2.30, bw, bh, fc=fc, ec=col, lw=1.6, r=0.12, z=2)
        rbox(ax, x + 0.04, 2.30 + bh - 0.58, bw - 0.08, 0.54, fc=col, ec="none", lw=0, r=0.09, z=3)
        ax.text(x + bw / 2, 2.30 + bh - 0.31, title, ha="center", va="center",
                fontsize=8.6, fontweight="bold", color=WHITE, zorder=4)
        ty = 2.30 + bh - 0.72
        for ln in lines:
            ax.text(x + 0.14, ty, ln, ha="left", va="top", fontsize=7.5, color=NAVY, zorder=4)
            ty -= 0.29

    for i in range(3):
        arr(ax, (xs[i] + bw + 0.02, 3.48), (xs[i + 1] - 0.02, 3.48), color=NAVY, lw=2.0, ms=13, z=5)

    # Bottom visual intuition bar: HOW ADAPTIVE ASYMMETRY REACTS TO HEADROOM
    rbox(ax, 0.16, 0.16, W - 0.32, 1.88, fc=BG_SOFT, ec=BORDER, lw=1.3, r=0.12, z=1)
    ax.text(0.36, 1.90, "INTUISI SEBAB–AKIBAT: MENGAPA AMBANG HARUS ADAPTIF TERHADAP HEADROOM?",
            ha="left", va="top", fontsize=8.7, fontweight="bold", color=NAVY, zorder=3)
    pill(ax, 10.22, 1.66, 1.64, 0.28, "ILUSTRASI KONSEP", fc=AMBER, fs=6.8, z=5)

    # Case A: Headroom Longgar (Jam Normal)
    rbox(ax, 0.36, 0.30, 5.56, 1.28, fc=WHITE, ec=GREEN, lw=1.4, r=0.10, z=2)
    pill(ax, 0.50, 1.24, 3.72, 0.26, "KONDISI A · HEADROOM LONGGAR (JAM NORMAL)", fc=GREEN, fs=6.7, z=4)
    ax.text(0.52, 1.00, "Ambang Evakuasi (cepat):", fontsize=7.1, color=SLATE, va="center", zorder=4)
    rbox(ax, 2.40, 0.88, 0.78, 0.24, fc=RED_M, ec="none", r=0.05, z=3)
    ax.text(3.28, 1.00, "Rendah → cepat hindari jalur buruk", fontsize=6.9, color=RED, fontweight="bold", va="center", zorder=4)

    ax.text(0.52, 0.58, "Ambang Pemulihan (ketat):", fontsize=7.1, color=SLATE, va="center", zorder=4)
    rbox(ax, 2.40, 0.46, 1.75, 0.24, fc=GREEN, ec="none", r=0.05, z=3)
    ax.text(4.24, 0.58, "Tinggi (Asimetri Lebar)", fontsize=6.9, color=GREEN, fontweight="bold", va="center", zorder=4)

    # Case B: Headroom Sempit (Jam Sibuk)
    rbox(ax, 6.24, 0.30, 5.62, 1.28, fc=WHITE, ec=AMBER, lw=1.4, r=0.10, z=2)
    pill(ax, 6.38, 1.24, 3.55, 0.26, "KONDISI B · HEADROOM SEMPIT (JAM SIBUK)", fc=AMBER, fs=6.7, z=4)
    ax.text(6.40, 1.00, "Ambang Evakuasi (hati-hati):", fontsize=7.1, color=SLATE, va="center", zorder=4)
    rbox(ax, 8.42, 0.88, 1.12, 0.24, fc=RED_M, ec="none", r=0.05, z=3)
    ax.text(9.62, 1.00, "Naik → cegah evakuasi palsu", fontsize=6.9, color=AMBER, fontweight="bold", va="center", zorder=4)

    ax.text(6.40, 0.58, "Ambang Pemulihan (sigap):", fontsize=7.1, color=SLATE, va="center", zorder=4)
    rbox(ax, 8.42, 0.46, 1.30, 0.24, fc=GREEN, ec="none", r=0.05, z=3)
    ax.text(9.80, 0.58, "Turun (Asimetri Sempit)", fontsize=6.9, color=BLUE, fontweight="bold", va="center", zorder=4)

    # Connecting arrow between stage 3 and bottom bar
    arr(ax, (7.61, 2.30), (7.61, 2.04), color=AMBER, lw=1.6, ls="--", ms=11, z=4)
    save_fig(fig, "fig_s3_concept.png")


# ===========================================================================
# 4. Slide 4 — Research Gap & Novelty
# ===========================================================================
def fig_s4_gap_novelty():
    W, H = 12.2, 4.90
    fig, ax = new_canvas(W, H, bg=WHITE)

    # Left: 4 Clusters of Prior Art (from Table 10 — 19 studies)
    ax.text(0.16, 4.78, "PETA PENELITIAN TERDAHULU (19 STUDI · TABEL 10 PROPOSAL)",
            ha="left", va="top", fontsize=9.0, fontweight="bold", color=NAVY)

    clusters = [
        ("Klaster 1 · Deteksi Perubahan Sekuensial", BLUE, BLUE_T,
         "Page (1954); Lorden (1971); Moustakides (1986); Xie et al. (2021);\nWang et al. (2002); Tartakovsky et al. (2006)",
         "Celah: fokus 1-arah / batas ARL; belum dikaitkan dengan komitmen per-koneksi & headroom"),
        ("Klaster 2 · Histeresis Handover & Auto-scaling", AMBER, AMBER_T,
         "Juan et al. (2022); Alhabo & Zhang (2018); Stevens-Navarro et al. (2008);\nTournaire et al. (2023); Natarajan et al. (2009)",
         "Celah: domain radio/cloud/transport atau butuh MDP penuh; bukan hash multi-WAN"),
        ("Klaster 3 · Pembagian Beban Multi-WAN, SD-WAN & PCC", RED, RED_T,
         "Cao et al. (2000); Akella et al. (2008); Troia et al. (2025); Ali et al. (2025);\nAmalia et al. (2022); Arfianita et al. (2024)",
         "Celah: rasio statis, SLA heuristik, atau ANN berat; mengabaikan osilasi & komitmen koneksi"),
        ("Klaster 4 · Karakterisasi Empiris Satelit LEO Starlink", TEAL, TEAL_T,
         "Ma et al. (2023); Hammer et al. (2024); Garcia et al. (2025)",
         "Celah: deskriptif (ungkap siklus 15 s & rain fade); belum mengusulkan kendali alokasi"),
    ]

    ys = [3.60, 2.46, 1.32, 0.18]
    for (title, col, fc, refs, gap), y in zip(clusters, ys):
        rbox(ax, 0.16, y, 6.28, 1.02, fc=fc, ec=col, lw=1.3, r=0.10, z=2)
        rbox(ax, 0.16, y, 0.10, 1.02, fc=col, ec="none", r=0.04, z=3)
        ax.text(0.38, y + 0.92, title, ha="left", va="top", fontsize=8.4, fontweight="bold", color=NAVY, zorder=4)
        ax.text(0.38, y + 0.65, refs, ha="left", va="top", fontsize=6.9, color=SLATE, zorder=4)
        ax.text(0.38, y + 0.22, gap, ha="left", va="top", fontsize=7.0, fontweight="bold", color=col, zorder=4)

    # Center convergence arrows -> Research Gap -> Novelty
    for y in ys:
        arr(ax, (6.46, y + 0.51), (7.14, 2.52), color=MUTED, lw=1.3, ms=10, z=3)

    # Right: Research Gap & 3 Pillars of Novelty
    rbox(ax, 7.16, 0.18, 4.90, 4.44, fc="#FAF5FF", ec=PURPLE, lw=1.8, r=0.14, z=2)
    pill(ax, 7.42, 4.24, 4.38, 0.32, "KEBARUAN PENELITIAN (NOVELTY)", fc=PURPLE, fs=8.2, z=4)

    rbox(ax, 7.36, 3.30, 4.50, 0.84, fc=WHITE, ec="#C4B5FD", lw=1.1, r=0.09, z=3)
    ax.text(7.50, 4.04, "Research Gap yang Ditutup:", ha="left", va="top", fontsize=7.6, fontweight="bold", color=PURPLE, zorder=4)
    ax.text(7.50, 3.80, "Belum ada metode yang menurunkan asimetri ambang deteksi\nsekuensial secara analitis dari komitmen per-koneksi & headroom\nuntuk pembagian beban hash multi-WAN yang berbagi risiko.",
            ha="left", va="top", fontsize=7.1, color=NAVY, zorder=4)

    novs = [
        ("N1 · Ambang Asimetris Adaptif Analitis",
         "Pasangan ambang evakuasi & pemulihan diturunkan dari\nkonsekuensi keputusan per-koneksi dan headroom (bukan tebakan).", BLUE),
        ("N2 · Integrasi CUSUM Dua Arah + Peta Aksi SRLG",
         "Meredam transien 15 s sekaligus mencegah limpahan beban\nantar-Starlink yang berbagi risiko cuaca & konstelasi.", TEAL),
        ("N3 · Remap Minimal Independen Merek Perangkat",
         "Kuantisasi hash perubahan minimal berbasis kejadian;\nditerapkan di PCC MikroTik & divalidasi di Linux nftables.", GREEN),
    ]
    nys = [2.28, 1.28, 0.28]
    for (t, d, col), ny in zip(novs, nys):
        rbox(ax, 7.36, ny, 4.50, 0.88, fc=WHITE, ec=col, lw=1.4, r=0.09, z=3)
        rbox(ax, 7.36, ny, 0.10, 0.88, fc=col, ec="none", r=0.04, z=4)
        ax.text(7.58, ny + 0.78, t, ha="left", va="top", fontsize=8.0, fontweight="bold", color=col, zorder=4)
        ax.text(7.58, ny + 0.50, d, ha="left", va="top", fontsize=7.0, color=SLATE, zorder=4)

    save_fig(fig, "fig_s4_gap_novelty.png")


# ===========================================================================
# 5. Slide 5 — Rumusan Masalah, Hipotesis, Tujuan & KPI
# ===========================================================================
def fig_s5_framework():
    W, H = 12.2, 4.85
    fig, ax = new_canvas(W, H, bg=WHITE)

    # Top: Rumusan Masalah Banner
    rbox(ax, 0.12, 3.84, W - 0.24, 0.92, fc="#EFF6FF", ec=BLUE, lw=1.6, r=0.12, z=2)
    pill(ax, 0.30, 4.42, 2.25, 0.28, "RUMUSAN MASALAH (1.3)", fc=NAVY, fs=7.5, z=4)
    ax.text(0.32, 4.26, "\"Bagaimana meningkatkan keandalan koneksi jaringan multi-WAN ketika terjadi degradasi\nkualitas jalur ISP berdasarkan parameter packet loss dan RTT?\"",
            ha="left", va="top", fontsize=9.4, fontweight="bold", color=NAVY, zorder=4)

    # Downward arrows to 3 columns
    arr(ax, (2.10, 3.84), (2.10, 3.48), color=BLUE, lw=1.8, ms=12)
    arr(ax, (6.10, 3.84), (6.10, 3.48), color=PURPLE, lw=1.8, ms=12)
    arr(ax, (10.10, 3.84), (10.10, 3.48), color=GREEN, lw=1.8, ms=12)

    # Col 1: 3 Tujuan Khusus (1.5)
    rbox(ax, 0.12, 0.18, 3.92, 3.28, fc=BG_SOFT, ec=BLUE, lw=1.4, r=0.12, z=2)
    pill(ax, 0.30, 3.12, 2.50, 0.28, "TUJUAN KHUSUS (SUBBAB 1.5)", fc=BLUE, fs=7.4, z=4)
    tujuans = [
        ("T1 · Model Deteksi & Ambang", "Merumuskan pembagian beban per-koneksi\ndengan CUSUM dua arah (loss & RTT) serta\nambang adaptif berbasis headroom."),
        ("T2 · Peta Aksi SRLG & Implementasi", "Merancang peta aksi sadar SRLG + kuantisasi\nminimal-remap, lalu mengimplementasikannya\npada PCC RouterOS & Linux nftables."),
        ("T3 · Evaluasi Komparatif", "Mengevaluasi kinerja terhadap PCC statis,\nk-sampel-berturut, dan CUSUM simetris dari\nsisi E, U, F, serta QoS sisi klien."),
    ]
    ty = 2.94
    for t, d in tujuans:
        rbox(ax, 0.28, ty - 0.84, 3.60, 0.84, fc=WHITE, ec=BORDER, lw=1.1, r=0.08, z=3)
        ax.text(0.42, ty - 0.10, t, ha="left", va="top", fontsize=7.9, fontweight="bold", color=BLUE, zorder=4)
        ax.text(0.42, ty - 0.34, d, ha="left", va="top", fontsize=6.9, color=SLATE, zorder=4)
        ty -= 0.94

    # Col 2: Hipotesis H1 & H2 (1.4 — TANPA H0)
    rbox(ax, 4.20, 0.18, 4.18, 3.28, fc="#FAF5FF", ec=PURPLE, lw=1.5, r=0.12, z=2)
    pill(ax, 4.38, 3.12, 3.82, 0.28, "HIPOTESIS PENELITIAN (1.4) · BELUM DIUJI", fc=PURPLE, fs=7.2, z=4)

    rbox(ax, 4.36, 1.66, 3.86, 1.32, fc=WHITE, ec=PURPLE, lw=1.3, r=0.10, z=3)
    pill(ax, 4.50, 2.66, 1.55, 0.24, "H1 · vs B & C (U setara)", fc=PURPLE, fs=6.8, z=4)
    ax.text(4.50, 2.54, "Ambang adaptif berbasis kondisi operasional\nmenurunkan paparan E dan frekuensi rekonfigurasi F\ndibandingkan histeresis k-sampel-berturut dan\nCUSUM simetris pada kapasitas tertahan U setara.",
            ha="left", va="top", fontsize=7.3, color=NAVY, zorder=4)

    rbox(ax, 4.36, 0.32, 3.86, 1.18, fc=WHITE, ec=TEAL, lw=1.3, r=0.10, z=3)
    pill(ax, 4.50, 1.18, 1.80, 0.24, "H2 · vs PCC Statis (A)", fc=TEAL, fs=6.8, z=4)
    ax.text(4.50, 1.06, "Sistem yang diusulkan menurunkan paparan E serta\nmemperbaiki QoS sisi klien (delay, jitter, packet\nloss, throughput) dibandingkan PCC statis saat\nterjadi degradasi jalur.",
            ha="left", va="top", fontsize=7.3, color=NAVY, zorder=4)

    # Col 3: 4 Indikator Evaluasi (E, U, F, QoS)
    rbox(ax, 8.54, 0.18, 3.54, 3.28, fc="#F0FDF4", ec=GREEN, lw=1.4, r=0.12, z=2)
    pill(ax, 8.72, 3.12, 2.65, 0.28, "INDIKATOR EVALUASI (TABEL 7)", fc=GREEN, fs=7.4, z=4)
    kpis = [
        ("E", "Paparan Degradasi", "Porsi koneksi baru/siklus ke jalur\nterdegradasi (GT 60 s) · Target: TURUN", RED),
        ("U", "Kapasitas Tertahan", "Porsi kapasitas jalur SEHAT (GT)\nyang dievakuasi · Pembanding setara", AMBER),
        ("F", "Frekuensi Rekonfigurasi", "Transisi status & remap PCC per jam\n(cegah flapping) · Target: TURUN", BLUE),
        ("QoS", "Kualitas Sisi Klien", "Delay, jitter, packet loss turun;\nthroughput naik (uji klien PC1)", GREEN),
    ]
    ky = 2.94
    for badge, nm, desc, col in kpis:
        rbox(ax, 8.70, ky - 0.64, 3.22, 0.64, fc=WHITE, ec=BORDER, lw=1.0, r=0.08, z=3)
        rbox(ax, 8.78, ky - 0.54, 0.56, 0.44, fc=col, ec="none", r=0.07, z=4)
        ax.text(9.06, ky - 0.32, badge, ha="center", va="center", fontsize=8.2, fontweight="bold", color=WHITE, zorder=5)
        ax.text(9.46, ky - 0.08, nm, ha="left", va="top", fontsize=7.6, fontweight="bold", color=NAVY, zorder=4)
        ax.text(9.46, ky - 0.30, desc, ha="left", va="top", fontsize=6.4, color=SLATE, zorder=4)
        ky -= 0.71

    save_fig(fig, "fig_s5_framework.png")


# ===========================================================================
# 6. Slide 6 — Arsitektur Metode Usulan & Studi Kasus PCC MikroTik
# ===========================================================================
def fig_s6_arch_case():
    W, H = 12.2, 4.85
    fig, ax = new_canvas(W, H, bg=WHITE)

    # TOP ZONE: KONTRIBUSI INTI — Kontroler Eksternal (Lapisan Keputusan)
    rbox(ax, 0.14, 2.02, W - 0.28, 2.74, fc="#EFF6FF", ec=BLUE, lw=1.8, r=0.14, z=1)
    pill(ax, 0.34, 4.40, 4.85, 0.30, "KONTRIBUSI INTI · LAPISAN KEPUTUSAN (KONTROLER EKSTERNAL)", fc=BLUE, fs=7.5, z=4)
    ax.text(11.86, 4.55, "Ubuntu 22.04 · Python 3.11.9 · Independen Merek", ha="right", va="center",
            fontsize=7.2, fontweight="bold", color=BLUE, zorder=4)

    # Fast Loop Strip
    rbox(ax, 0.34, 3.12, 11.52, 1.16, fc=WHITE, ec=TEAL, lw=1.3, r=0.10, z=2)
    ax.text(0.50, 4.18, "LOOP CEPAT  (Δt ≈ 6 s · ringan: penjumlahan & perbandingan)", ha="left", va="top",
            fontsize=7.6, fontweight="bold", color=TEAL, zorder=4)
    fast_nodes = [
        ("1. Probe /ping", "M=2 target/WAN\n(1.1.1.1 & 8.8.8.8)", TEAL),
        ("2. Observasi", "Pola y -> LLR\n(median 900 s)", TEAL),
        ("3. CUSUM 2-Arah", "S_down & S_up\n(reset keduanya)", BLUE),
        ("4. Peta Aksi SRLG", "Status -> Bobot\n(SL -> FO)", PURPLE),
        ("5. Kuantisasi Q_N", "Remap minimal\n+ cek invarian", GREEN),
    ]
    fw = 2.04
    fxs = [0.50 + i * 2.28 for i in range(5)]
    for (t, s, c), x in zip(fast_nodes, fxs):
        rbox(ax, x, 3.22, fw, 0.74, fc=BG_SOFT, ec=c, lw=1.3, r=0.08, z=3)
        ax.text(x + fw / 2, 3.84, t, ha="center", va="top", fontsize=7.6, fontweight="bold", color=c, zorder=4)
        ax.text(x + fw / 2, 3.58, s, ha="center", va="top", fontsize=6.5, color=SLATE, zorder=4)
    for i in range(4):
        arr(ax, (fxs[i] + fw, 3.59), (fxs[i + 1], 3.59), color=TEAL, lw=1.5, ms=10, z=4)

    # Slow Loop + Store Strip
    rbox(ax, 0.34, 2.16, 7.62, 0.84, fc="#FFFBEB", ec=AMBER, lw=1.3, r=0.10, z=2)
    ax.text(0.50, 2.90, "LOOP LAMBAT  (setiap 120 s · tidak ubah status & tidak ubah q0)", ha="left", va="top",
            fontsize=7.5, fontweight="bold", color=AMBER, zorder=4)
    ax.text(0.50, 2.60, "Baca connection_stock (K), counter mangle new (λ), trafik antarmuka  →  Hukum Little (L = K/λ) & Headroom H(t)  →  Perbarui (h↓, h↑)",
            ha="left", va="top", fontsize=6.9, color=NAVY, zorder=4)
    # Arrow from slow loop up to CUSUM/Threshold
    arr(ax, (6.10, 3.00), (6.10, 3.22), color=AMBER, lw=1.6, ls="--", ms=10, z=5)

    rbox(ax, 8.16, 2.16, 3.70, 0.84, fc=WHITE, ec=NAVY_L, lw=1.3, r=0.10, z=2)
    ax.text(8.32, 2.90, "STORE JSONL PRIMER + SAFETY", ha="left", va="top", fontsize=7.4, fontweight="bold", color=NAVY, zorder=4)
    ax.text(8.32, 2.60, "Catat dulu baru tulis (0 tulis saat stabil);\nkontroler mati → data plane tetap jalan (fail-static).",
            ha="left", va="top", fontsize=6.7, color=SLATE, zorder=4)

    # BOTTOM ZONE: STUDI KASUS IMPLEMENTASI & PENGUJIAN
    rbox(ax, 0.14, 0.12, W - 0.28, 1.54, fc="#F0FDF4", ec=GREEN, lw=1.6, ls="--", r=0.14, z=1)
    pill(ax, 0.34, 1.42, 4.45, 0.28, "STUDI KASUS IMPLEMENTASI & PENGUJIAN (AKTUATOR)", fc=GREEN, fs=7.0, z=4)

    # Left: PCC MikroTik (Main Case Study)
    rbox(ax, 0.34, 0.24, 7.62, 1.10, fc=WHITE, ec=NAVY, lw=1.5, r=0.10, z=2)
    ax.text(0.52, 1.22, "Studi Kasus Utama: Router MikroTik RB1100AHx4 (RouterOS 7.22.2 · PCC)",
            ha="left", va="top", fontsize=8.3, fontweight="bold", color=NAVY, zorder=4)
    ax.text(0.52, 0.94, "• 3 WAN: FO (ether3-ISP-C), Starlink A (ether1-ISP-A), Starlink B (ether2-ISP-B) → Switch Client → Pelanggan RT/RW Net",
            ha="left", va="top", fontsize=6.9, color=SLATE, zorder=4)
    ax.text(0.52, 0.68, "• Aktuasi ringan: hanya mengubah routing-mark pada aturan PCC yang berpindah (koneksi aktif aman lewat NAT/conntrack)",
            ha="left", va="top", fontsize=6.9, color=SLATE, zorder=4)
    ax.text(0.52, 0.42, "• Komunikasi: RouterOS API-SSL port 8729 (librouteros) · akun ctrl-ro (bayangan) & ctrl-rw (aktif)",
            ha="left", va="top", fontsize=6.9, color=BLUE, fontweight="bold", zorder=4)

    # Right: Linux nftables (Vendor-Independent Verification)
    rbox(ax, 8.16, 0.24, 3.70, 1.10, fc=WHITE, ec=TEAL, lw=1.4, r=0.10, z=2)
    ax.text(8.32, 1.22, "Aktuator Pembanding: Linux nftables",
            ha="left", va="top", fontsize=8.2, fontweight="bold", color=TEAL, zorder=4)
    ax.text(8.32, 0.92, "• Pemetaan numgen / jhash ke tanda rute\n• Dijalankan di host kontroler (mode bayangan\n  & uji terkendali tc/netem)\n• Buktikan metode tidak terikat merek router",
            ha="left", va="top", fontsize=6.8, color=SLATE, zorder=4)

    # API-SSL Double Arrow placed in clear gap to the right of the green pill (x=5.35)
    arr(ax, (5.35, 2.02), (5.35, 1.36), color=NAVY, lw=2.0, double=True, ms=12, z=5)
    ax.text(5.52, 1.82, "RouterOS API-SSL :8729 (/ping · /print · /mangle/set)", ha="left", va="center",
            fontsize=6.9, fontweight="bold", color=NAVY, zorder=5)
    arr(ax, (10.00, 2.02), (10.00, 1.36), color=TEAL, lw=1.6, ls="--", double=True, ms=11, z=5)
    ax.text(10.16, 1.82, "Adapter nftables", ha="left", va="center", fontsize=6.8, fontweight="bold", color=TEAL, zorder=5)

    save_fig(fig, "fig_s6_arch_case.png")


# ===========================================================================
# 7. Slide 7 — Bukti Studi Pendahuluan (Real Empirical Data Charts)
# ===========================================================================
def fig_s7_evidence():
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(7.6, 3.55), dpi=240)
    fig.patch.set_facecolor(WHITE)

    # Panel (a): Real Oscillation Reduction (Tabel 11 — Starlink A 105.8 jam, 19 sesi)
    labels1 = ["k-berturut\n(k = 3)", "CUSUM\nSimetris\n(h = 12)", "CUSUM\nAsimetris\n(h↓=12, h↑=48)"]
    vals1 = [387, 79, 60]
    rates1 = ["3,66/jam", "0,75/jam", "0,57/jam"]
    cols1 = [RED_M, AMBER_M, GREEN]
    bars1 = ax1.bar(labels1, vals1, color=cols1, width=0.56, edgecolor="none", zorder=3)
    ax1.set_title("(a) Perubahan Status Starlink A (105,8 jam · 19 sesi)", fontsize=8.4, fontweight="bold", color=NAVY, pad=10)
    ax1.set_ylabel("Jumlah Perubahan Status", fontsize=7.6, color=SLATE)
    ax1.set_ylim(0, 465)
    ax1.grid(axis="y", color="#E2E8F0", ls="--", lw=0.7, zorder=0)
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)
    ax1.tick_params(axis="x", labelsize=7.2, colors=NAVY)
    ax1.tick_params(axis="y", labelsize=7.2, colors=SLATE)
    for b, v, r in zip(bars1, vals1, rates1):
        ax1.text(b.get_x() + b.get_width() / 2, v + 10, f"{v}\n({r})", ha="center", va="bottom",
                 fontsize=7.3, fontweight="bold", color=NAVY)
    ax1.annotate("-84,5%", xy=(2, 128), xytext=(1.22, 305),
                 arrowprops=dict(arrowstyle="->", color=GREEN, lw=1.5),
                 fontsize=8.2, fontweight="bold", color=GREEN,
                 bbox=dict(boxstyle="round,pad=0.25", fc=GREEN_T, ec=GREEN, lw=1.0))

    # Panel (b): Real Exposure E Reduction (Sesi 13 Nov pagi — degradasi Starlink nyata)
    labels2 = ["PCC Statis\n1:1:1", "k-berturut\n(k = 3)", "CUSUM\nSimetris\n(1×)", "CUSUM\nAsimetris\n(4×)"]
    vals2 = [6.62, 6.24, 1.53, 0.18]
    cols2 = ["#94A3B8", RED_M, AMBER_M, GREEN]
    bars2 = ax2.bar(labels2, vals2, color=cols2, width=0.56, edgecolor="none", zorder=3)
    ax2.set_title("(b) Paparan E · Sesi 13 Nov (Degradasi Nyata)", fontsize=8.4, fontweight="bold", color=NAVY, pad=10)
    ax2.set_ylabel("Paparan Jalur Terdegradasi E (%)", fontsize=7.6, color=SLATE)
    ax2.set_ylim(0, 8.2)
    ax2.grid(axis="y", color="#E2E8F0", ls="--", lw=0.7, zorder=0)
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)
    ax2.tick_params(axis="x", labelsize=7.1, colors=NAVY)
    ax2.tick_params(axis="y", labelsize=7.2, colors=SLATE)
    for b, v in zip(bars2, vals2):
        ax2.text(b.get_x() + b.get_width() / 2, v + 0.18, f"{v:.2f}%".replace(".", ","),
                 ha="center", va="bottom", fontsize=7.4, fontweight="bold", color=NAVY)
    ax2.annotate("F: 55 → 1,6/jam", xy=(3, 0.95), xytext=(1.68, 4.5),
                 arrowprops=dict(arrowstyle="->", color=BLUE, lw=1.4),
                 fontsize=7.5, fontweight="bold", color=BLUE,
                 bbox=dict(boxstyle="round,pad=0.25", fc=BLUE_T, ec=BLUE, lw=1.0))

    fig.tight_layout(pad=1.0)
    save_fig(fig, "fig_s7_evidence.png")


# ===========================================================================
# 8. Backup B3 — Dasar Pemilihan Metode (5-Method Comparison Matrix)
# ===========================================================================
def fig_b3_method_comp():
    W, H = 12.0, 4.75
    fig, ax = new_canvas(W, H, bg=WHITE)

    headers = [
        ("Metode", 0.15, 2.35),
        ("Memori Lintas\nWaktu", 2.55, 1.45),
        ("Timbang Kekuatan\nBukti (LLR)", 4.05, 1.55),
        ("Komputasi\nRingan", 5.65, 1.35),
        ("Adaptif thd\nHeadroom & Komitmen", 7.05, 1.95),
        ("Alasan Evaluasi / Posisi", 9.05, 2.82),
    ]
    for h, x, w in headers:
        rbox(ax, x, 4.10, w, 0.56, fc=NAVY, ec="none", r=0.06, z=3)
        ax.text(x + w / 2, 4.38, h, ha="center", va="center", fontsize=7.6, fontweight="bold", color=WHITE, zorder=4)

    rows = [
        ("Skoring Multi-Kriteria\n(SAW / AHP / TOPSIS)", "Tidak", "Tidak", "Ya", "Tidak",
         "Keputusan sesaat; mudah terpicu\ntransien 15 s Starlink (Wang & Kuo, 2013)", False),
        ("Machine Learning / ANN\n(mis. Ali et al., 2025)", "Sebagian", "Implisit", "Berat", "Tidak eksplisit",
         "Butuh data latih besar & komputasi berat;\njaminan batas alarm palsu lemah", False),
        ("Markov Decision Process\n(Stevens-Navarro; Tournaire)", "Ya", "Model penuh", "Berat", "Eksak (mahal)",
         "Butuh matriks transisi lengkap;\nkompleksitas tinggi (di luar cakupan 1.7)", False),
        ("Histeresis k-Sampel\n(failover umum)", "Ya (hitung)", "Tidak", "Ya", "Heuristik tetap",
         "Setarakan 1 sampel buruk FO & LEO;\nflapping tinggi (387x di SL-A, Tabel 11)", False),
        ("CUSUM Dua Arah +\nAmbang Adaptif (USULAN)", "Ya (akumulasi)", "Ya (LLR)", "Sangat ringan", "Ya (Lorden + H)",
         "Optimal orde-pertama (Lorden 1971;\nMoustakides 1986); ringan & terkalibrasi", True),
    ]

    ys = [3.34, 2.58, 1.82, 1.06, 0.22]
    for (m, c1, c2, c3, c4, note, is_us), y in zip(rows, ys):
        h = 0.74 if is_us else 0.68
        fc = "#ECFDF5" if is_us else BG_SOFT
        ec = GREEN if is_us else BORDER
        lw = 1.8 if is_us else 0.9
        vals = [m, c1, c2, c3, c4, note]
        for idx, ((_, x, w), v) in enumerate(zip(headers, vals)):
            cell_fc = fc
            tcol = NAVY
            if idx in (1, 2, 3, 4):
                if v.startswith("Ya") or v.startswith("Sangat"):
                    cell_fc = GREEN_T if is_us else "#F0FDF4"
                    tcol = GREEN
                elif v.startswith("Tidak") or v.startswith("Berat") or v.startswith("Heuristik"):
                    cell_fc = RED_T
                    tcol = RED
                else:
                    cell_fc = AMBER_T
                    tcol = AMBER
            rbox(ax, x, y, w, h, fc=cell_fc, ec=ec, lw=lw, r=0.06, z=2)
            ha = "left" if idx in (0, 5) else "center"
            tx = x + 0.10 if ha == "left" else x + w / 2
            ax.text(tx, y + h / 2, v, ha=ha, va="center",
                    fontsize=7.3 if idx == 0 else 7.0,
                    fontweight="bold" if (is_us or idx in (0, 1, 2, 3, 4)) else "normal",
                    color=GREEN if (is_us and idx == 0) else tcol, zorder=4)

    save_fig(fig, "fig_b3_method_comp.png")


# ===========================================================================
# 9. Backup B4 — Mekanisme PCC, Komitmen Per-Koneksi, & Minimal Remap
# ===========================================================================
def fig_b4_pcc_remap():
    W, H = 12.0, 4.45
    fig, ax = new_canvas(W, H, bg=WHITE)

    # Top: Normal N=3 (1:1:1)
    rbox(ax, 0.12, 2.38, 11.76, 1.96, fc=BG_SOFT, ec=BORDER, lw=1.2, r=0.12, z=1)
    pill(ax, 0.30, 3.98, 4.10, 0.28, "KONDISI NORMAL · RASIO NOMINAL 1:1:1 (N = 3)", fc=NAVY, fs=7.3, z=4)

    card(ax, 0.30, 2.56, 2.15, 1.24, "Koneksi Baru Masuk", ["Hash (src/dst IP+port)", "both-addresses-and-ports", "Dipetakan ke N=3 grup"],
         accent=BLUE, fc=BLUE_T, hs=8.0, bs=6.8, pad=0.09)
    card(ax, 2.86, 2.56, 2.75, 1.24, "Aturan Mangle PCC", ["3/0 -> routing-mark to-FO", "3/1 -> routing-mark to-SL-A", "3/2 -> routing-mark to-SL-B"],
         accent=NAVY, fc=WHITE, hs=8.0, bs=6.9, pad=0.09)
    card(ax, 6.02, 2.56, 2.40, 1.24, "NAT / Conntrack", ["Menambat koneksi aktif", "di jalur awalnya hingga", "sesi berakhir (komitmen)"],
         accent=PURPLE, fc=PURPLE_T, hs=8.0, bs=6.8, pad=0.09)

    # 3 WAN output pills
    for idx, (lbl, col, fc) in enumerate([("FO (ether3-ISP-C)", TEAL, TEAL_T),
                                          ("SL-A (ether1-ISP-A)", AMBER, AMBER_T),
                                          ("SL-B (ether2-ISP-B)", AMBER, AMBER_T)]):
        yy = 3.44 - idx * 0.42
        rbox(ax, 8.86, yy, 2.80, 0.34, fc=fc, ec=col, lw=1.3, r=0.07, z=3)
        ax.text(10.26, yy + 0.17, lbl, ha="center", va="center", fontsize=7.4, fontweight="bold", color=NAVY, zorder=4)
        arr(ax, (8.42, 3.18), (8.86, yy + 0.17), color=col, lw=1.4, ms=10, z=4)

    arr(ax, (2.45, 3.18), (2.86, 3.18), color=BLUE, lw=1.6, ms=11, z=4)
    arr(ax, (5.61, 3.18), (6.02, 3.18), color=NAVY, lw=1.6, ms=11, z=4)

    # Bottom: Evakuasi SL-A -> FO (Minimal Remap — Pers. 10)
    rbox(ax, 0.12, 0.12, 11.76, 2.08, fc="#FFF7ED", ec=AMBER, lw=1.5, r=0.12, z=1)
    pill(ax, 0.30, 1.84, 5.55, 0.28, "SAAT STARLINK A DIEVAKUASI · KUANTISASI MINIMAL REMAP (PERS. 10)", fc=AMBER, fs=7.3, z=4)

    buckets = [
        ("Kelompok 3/0", "FO  →  FO", "TETAP (0 ubah)", GREEN, GREEN_T),
        ("Kelompok 3/1", "SL-A  →  FO", "1 UBAH (new-routing-mark)", RED, RED_T),
        ("Kelompok 3/2", "SL-B  →  SL-B", "TETAP (0 ubah)", GREEN, GREEN_T),
    ]
    for i, (b, tr, st, col, fc) in enumerate(buckets):
        bx = 0.32 + i * 2.45
        rbox(ax, bx, 0.30, 2.26, 1.38, fc=fc, ec=col, lw=1.5, r=0.10, z=3)
        ax.text(bx + 1.13, 1.54, b, ha="center", va="top", fontsize=8.2, fontweight="bold", color=NAVY, zorder=4)
        ax.text(bx + 1.13, 1.18, tr, ha="center", va="top", fontsize=8.4, fontweight="bold", color=col, zorder=4)
        pill(ax, bx + 0.16, 0.42, 1.94, 0.32, st, fc=col, fs=6.7, z=4)

    # Right summary card: RouterOS vs nftables
    rbox(ax, 7.72, 0.30, 3.96, 1.38, fc=WHITE, ec=BLUE, lw=1.4, r=0.10, z=3)
    ax.text(7.88, 1.56, "Hasil: Rasio FO 2/3, SL-B 1/3 (SL-A 0/3)", ha="left", va="top",
            fontsize=7.8, fontweight="bold", color=NAVY, zorder=4)
    ax.text(7.88, 1.24, "• Hanya 1 aturan mangle ditulis via API-SSL\n• Koneksi lama di SL-A TIDAK diputus (conntrack)\n• Independen merek: di Linux nftables, operasi\n  setara memperbarui peta numgen/jhash → rute",
            ha="left", va="top", fontsize=6.9, color=SLATE, zorder=4)

    save_fig(fig, "fig_b4_pcc_remap.png")


# ===========================================================================
# 10. Backup B5 — Karakteristik ISP & Bukti SRLG
# ===========================================================================
def fig_b5_isp_srlg():
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.6, 3.75), dpi=240,
                                   gridspec_kw={"width_ratios": [1.15, 1.0]})
    fig.patch.set_facecolor(WHITE)

    # Panel (a): Real Empirical Co-degradation Probability (SRLG)
    cats = ["Peluang dasar\nSL-B buruk\n(q0(11) = 0,61%)", "Peluang SL-B buruk\nsaat SL-A buruk\n(gabungan 5 sesi)"]
    vals = [0.606, 64.0]
    bars = ax1.bar(cats, vals, color=[BLUE, RED], width=0.46, zorder=3)
    ax1.set_title("(a) Bukti Empiris SRLG Dua Starlink (Studi Pendahuluan)", fontsize=8.8, fontweight="bold", color=NAVY, pad=10)
    ax1.set_ylabel("Peluang (%)", fontsize=8.0, color=SLATE)
    ax1.set_ylim(0, 82)
    ax1.grid(axis="y", color="#E2E8F0", ls="--", lw=0.7, zorder=0)
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)
    ax1.tick_params(axis="x", labelsize=7.8, colors=NAVY)
    ax1.tick_params(axis="y", labelsize=7.6, colors=SLATE)
    ax1.text(0, 2.5, "0,61%", ha="center", va="bottom", fontsize=8.5, fontweight="bold", color=BLUE)
    ax1.text(1, 66.0, "64,0%\n(rentang 57–78%)", ha="center", va="bottom", fontsize=8.5, fontweight="bold", color=RED)
    ax1.annotate("≈ 86× peluang dasar!\n(tidak independen · Cui et al., 2002)",
                 xy=(0.82, 54), xytext=(0.06, 44),
                 arrowprops=dict(arrowstyle="->", color=RED, lw=1.6),
                 fontsize=7.6, fontweight="bold", color=RED,
                 bbox=dict(boxstyle="round,pad=0.30", fc=RED_T, ec=RED, lw=1.1))

    # Panel (b): Observed WAN Load vs FO Peak Capacity (Malam 25 Nov 2026)
    cats2 = ["Puncak FO\nteramati\n(ether3-ISP-C)", "Rerata beban\ntotal 3 WAN\n(25 Nov malam)", "Puncak beban\ntotal 3 WAN\n(25 Nov malam)"]
    vals2 = [82, 110, 174]
    bars2 = ax2.bar(cats2, vals2, color=[TEAL, AMBER, RED], width=0.48, zorder=3)
    ax2.axhline(82, color=TEAL, ls="--", lw=1.3, zorder=2)
    ax2.set_title("(b) Beban Total WAN vs Kapasitas Teramati FO", fontsize=8.8, fontweight="bold", color=NAVY, pad=10)
    ax2.set_ylabel("Throughput (Mbps)", fontsize=8.0, color=SLATE)
    ax2.set_ylim(0, 210)
    ax2.grid(axis="y", color="#E2E8F0", ls="--", lw=0.7, zorder=0)
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)
    ax2.tick_params(axis="x", labelsize=7.5, colors=NAVY)
    ax2.tick_params(axis="y", labelsize=7.6, colors=SLATE)
    for b, v in zip(bars2, vals2):
        ax2.text(b.get_x() + b.get_width() / 2, v + 4, f"{v} Mbps", ha="center", va="bottom",
                 fontsize=8.2, fontweight="bold", color=NAVY)
    ax2.annotate("Batas puncak FO (82 Mbps)", xy=(0.45, 82), xytext=(0.45, 148),
                 arrowprops=dict(arrowstyle="->", color=TEAL, lw=1.3),
                 fontsize=7.3, fontweight="bold", color=TEAL, ha="center",
                 bbox=dict(boxstyle="round,pad=0.24", fc=TEAL_T, ec=TEAL, lw=0.9))

    fig.tight_layout(pad=1.2)
    save_fig(fig, "fig_b5_isp_srlg.png")


# ===========================================================================
# 11. Backup B6 — Klasifikasi RTT & Packet Loss (M = 2 Target)
# ===========================================================================
def fig_b6_obs_pattern():
    W, H = 11.8, 3.65
    fig, ax = new_canvas(W, H, bg=WHITE)

    # Left: Probe pipeline
    card(ax, 0.12, 1.96, 2.95, 1.56, "1. Probe Aktif (API-SSL)",
         ["Router menjalankan /ping count=1", "keluar tiap antarmuka WAN", "ke M = 2 target independen:",
          "• Target 1: 1.1.1.1 (Cloudflare)", "• Target 2: 8.8.8.8 (Google)"],
         accent=BLUE, fc=BLUE_T, hs=8.3, bs=7.0, pad=0.10)

    card(ax, 0.12, 0.16, 2.95, 1.52, "2. Klasifikasi Biner Pers. (1)",
         ["Target g buruk (b_k,g = 1) jika:", "• Paket hilang (received = 0), ATAU",
          "• RTT > median bergulir + 30 ms", "  (jendela W = 900 s / ~150 siklus)", "Selain itu baik (b_k,g = 0)"],
         accent=TEAL, fc=TEAL_T, hs=8.3, bs=7.0, pad=0.10)

    arr(ax, (1.60, 1.96), (1.60, 1.68), color=BLUE, lw=1.8, ms=12)
    arr(ax, (3.07, 0.92), (3.65, 1.80), color=TEAL, lw=1.8, ms=12)

    # Right: 2x2 Pattern Matrix {00, 10, 01, 11}
    rbox(ax, 3.68, 0.16, 8.00, 3.36, fc=BG_SOFT, ec=BORDER, lw=1.3, r=0.12, z=1)
    ax.text(3.90, 3.38, "3. PEMBENTUKAN POLA y_k = (b_k,1 , b_k,2) — MEMISAHKAN GANGGUAN TARGET VS JALUR",
            ha="left", va="top", fontsize=8.3, fontweight="bold", color=NAVY, zorder=3)

    cells = [
        ("Pola 00", "Kedua Target Baik", "Jalur normal · kontribusi LLR negatif\nℓ(00) = −0,288 nat (bukti pulih)", GREEN, GREEN_T, 3.90, 1.72),
        ("Pola 10", "Hanya Target 1 Buruk", "Cenderung anomali target 1.1.1.1\nℓ(10) = −0,288 nat (bukan degradasi jalur)", AMBER, AMBER_T, 7.82, 1.72),
        ("Pola 01", "Hanya Target 2 Buruk", "Cenderung anomali target 8.8.8.8\nℓ(01) = −0,288 nat (bukan degradasi jalur)", AMBER, AMBER_T, 3.90, 0.30),
        ("Pola 11", "KEDUA Target Buruk Serentak", "Bukti kuat gangguan pada JALUR WAN!\nℓ(11) = +3,63 (SL-A) / +3,74 (SL-B) / +8,48 (FO)", RED, RED_T, 7.82, 0.30),
    ]
    for p, h, d, col, fc, x, y in cells:
        rbox(ax, x, y, 3.68, 1.24, fc=fc, ec=col, lw=1.6, r=0.10, z=2)
        pill(ax, x + 0.14, y + 0.86, 0.96, 0.26, p, fc=col, fs=7.5, z=4)
        ax.text(x + 1.22, y + 0.99, h, ha="left", va="center", fontsize=8.0, fontweight="bold", color=NAVY, zorder=4)
        ax.text(x + 0.14, y + 0.72, d, ha="left", va="top", fontsize=7.0, color=SLATE, zorder=4)

    save_fig(fig, "fig_b6_obs_pattern.png")


# ===========================================================================
# 12. Backup B7 — Median Bergulir (Illustrative Concept)
# ===========================================================================
def fig_b7_rolling_median():
    rng = np.random.default_rng(42)
    t = np.arange(0, 200)  # 200 siklus (~20 menit pada dt=6s)
    # Baseline RTT drifting slightly (e.g. LEO orbital shift 42 -> 48 ms)
    base = 42.0 + 5.0 * (1 / (1 + np.exp(-(t - 100) / 18.0)))
    rtt = base + rng.normal(0, 3.2, size=len(t))
    # Inject isolated 15 s spikes (1-2 cycles) and a true sustained degradation (t=135..160)
    for sp in [25, 58, 84]:
        rtt[sp] += 65.0
    rtt[135:158] += rng.uniform(42.0, 95.0, size=23)

    # Pre-seed 100 clean baseline samples so rolling window W=100 (~10-15 min) matches W=900 s behavior
    pre = 42.0 + rng.normal(0, 3.0, size=100)
    full_rtt = np.concatenate([pre, rtt])
    W_win = 100
    med = np.array([np.median(full_rtt[i + 100 - W_win:i + 101]) for i in range(len(t))])
    mean = np.array([np.mean(full_rtt[i + 100 - W_win:i + 101]) for i in range(len(t))])
    thresh = med + 30.0

    fig, ax = plt.subplots(figsize=(11.4, 3.75), dpi=240)
    fig.patch.set_facecolor(WHITE)

    ax.axvspan(135, 158, color=RED_T, alpha=0.65, label="Episode degradasi nyata (RTT > median + 30 ms)")
    ax.plot(t, rtt, color="#64748B", lw=1.1, alpha=0.85, label="RTT sampel /ping (ms)")
    ax.plot(t, mean, color=AMBER, lw=1.5, ls="--", label="Rata-rata bergerak (mudah tertarik lonjakan/outlier)")
    ax.plot(t, med, color=BLUE, lw=2.0, label="Median bergulir med_W(RTT) (tahan outlier & ikuti baseline)")
    ax.plot(t, thresh, color=RED, lw=1.8, ls=":", label="Ambang klasifikasi buruk: med_W(RTT) + 30 ms")

    bad_idx = np.where(rtt > thresh)[0]
    ax.scatter(bad_idx, rtt[bad_idx], color=RED, s=24, zorder=5, label="Sampel diklasifikasi buruk (b = 1)")

    ax.annotate("Lonjakan singkat:\nmedian tetap stabil,\nrata-rata terangkat",
                xy=(58, rtt[58]), xytext=(65, 118),
                arrowprops=dict(arrowstyle="->", color=AMBER, lw=1.3),
                fontsize=7.3, fontweight="bold", color=AMBER,
                bbox=dict(boxstyle="round,pad=0.25", fc=AMBER_T, ec=AMBER, lw=0.9))
    ax.annotate("Baseline bergeser alami:\nmedian ikut beradaptasi",
                xy=(110, med[110]), xytext=(86, 20),
                arrowprops=dict(arrowstyle="->", color=BLUE, lw=1.3),
                fontsize=7.3, fontweight="bold", color=BLUE,
                bbox=dict(boxstyle="round,pad=0.25", fc=BLUE_T, ec=BLUE, lw=0.9))

    ax.set_title("Ilustrasi Konsep: Ketahanan Median Bergulir (W = 900 s / ~150 siklus) vs Rata-Rata Bergerak",
                 fontsize=9.0, fontweight="bold", color=NAVY, pad=8)
    ax.set_xlabel("Indeks Siklus Pengamatan (k)", fontsize=8.0, color=SLATE)
    ax.set_ylabel("RTT (ms)", fontsize=8.0, color=SLATE)
    ax.set_ylim(10, 160)
    ax.set_xlim(0, 199)
    ax.grid(True, color="#E2E8F0", ls="--", lw=0.6)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.legend(loc="upper left", ncol=2, fontsize=7.0, frameon=True, facecolor=WHITE, edgecolor=BORDER)
    fig.tight_layout(pad=0.6)
    save_fig(fig, "fig_b7_rolling_median.png")


# ===========================================================================
# 13. Backup B9 — CUSUM Dua Arah Dynamics (Illustrative Concept)
# ===========================================================================
def fig_b9_cusum():
    # Exact two-value LLR of Starlink A from Tabel 6: l(11)=+3.63, l(other)=-0.288
    n = 155
    y11 = np.zeros(n, dtype=int)
    # Transient 15s spike (2 cycles) at k=15..16 -> S_down = 7.26 < 12 -> rejected
    y11[15:17] = 1
    # Sustained degradation at k=30..50
    y11[30:35] = 1
    y11[37:41] = 1
    y11[43:46] = 1
    y11[48:50] = 1
    # Recovery cleanly after k=50 -> S_up grows by +0.288/cycle, hits h_up=24 around k=134

    h_down, h_up = 12.0, 24.0
    S_dn = np.full(n, np.nan)
    S_up = np.full(n, np.nan)
    cur_st = 0  # 0=SEHAT, 1=DIEVAKUASI
    s_d, s_u = 0.0, 0.0
    evac_k, rec_k = None, None
    for k in range(n):
        llr = 3.63 if y11[k] == 1 else -0.288
        s_d = max(0.0, s_d + llr)
        s_u = max(0.0, s_u - llr)
        if cur_st == 0:
            S_dn[k] = s_d
            if s_d >= h_down:
                cur_st = 1
                evac_k = k
                s_d, s_u = 0.0, 0.0  # reset KEDUA statistik!
        else:
            S_up[k] = s_u
            if s_u >= h_up:
                cur_st = 0
                rec_k = k
                s_d, s_u = 0.0, 0.0  # reset KEDUA statistik!

    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(11.4, 3.95), dpi=240, sharex=True,
                                   gridspec_kw={"height_ratios": [1.0, 2.25]})
    fig.patch.set_facecolor(WHITE)

    ax1.bar(np.arange(n), y11, color=RED, width=0.82, label="Pola y_k = 11 (kedua target buruk)")
    ax1.set_yticks([0, 1])
    ax1.set_yticklabels(["Lainnya", "11"], fontsize=7.5)
    ax1.set_title("Ilustrasi Konsep: Dinamika CUSUM Dua Arah Aktif (ℓ(11) = +3,63; ℓ(lainnya) = −0,288 · Reset Kedua Statistik)",
                  fontsize=8.6, fontweight="bold", color=NAVY, pad=6)
    ax1.annotate("Transien 15 s (2 siklus):\nS↓ = 7,26 < h↓ → DITOLAK",
                 xy=(15.5, 1.0), xytext=(2, 1.08),
                 fontsize=7.0, fontweight="bold", color=AMBER,
                 bbox=dict(boxstyle="round,pad=0.2", fc=AMBER_T, ec=AMBER, lw=0.8))
    ax1.set_ylim(0, 1.55)
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)
    ax1.legend(loc="upper right", fontsize=7.0, frameon=True)

    if evac_k is not None and rec_k is not None:
        ax2.axvspan(evac_k, rec_k, color=RED_T, alpha=0.52, label="Status DIEVAKUASI (koneksi baru dialihkan ke FO)")
    ax2.plot(np.arange(n), S_dn, color=RED, lw=2.0, label="S↓ aktif saat SEHAT (bukti degradasi)")
    ax2.plot(np.arange(n), S_up, color=GREEN, lw=2.0, ls="--", label="S↑ aktif saat DIEVAKUASI (bukti pemulihan)")
    ax2.axhline(h_down, color=RED, lw=1.1, ls=":", label=f"Ambang evakuasi h↓ = {h_down:.0f}")
    ax2.axhline(h_up, color=GREEN, lw=1.1, ls=":", label=f"Ambang pemulihan h↑ = {h_up:.0f} (contoh 2× h↓)")

    if evac_k is not None:
        ax2.annotate("S↓ ≥ h↓ → EVAKUASI\n(reset S↓=0 & S↑=0)",
                     xy=(evac_k, h_down), xytext=(evac_k - 27, 17.5),
                     arrowprops=dict(arrowstyle="->", color=RED, lw=1.3),
                     fontsize=7.2, fontweight="bold", color=RED,
                     bbox=dict(boxstyle="round,pad=0.22", fc=WHITE, ec=RED, lw=0.9))
    if rec_k is not None:
        ax2.annotate("S↑ ≥ h↑ → PULIH\n(reset S↓=0 & S↑=0)",
                     xy=(rec_k, h_up), xytext=(rec_k - 30, 11.0),
                     arrowprops=dict(arrowstyle="->", color=GREEN, lw=1.4),
                     fontsize=7.2, fontweight="bold", color=GREEN,
                     bbox=dict(boxstyle="round,pad=0.22", fc=WHITE, ec=GREEN, lw=0.9))

    ax2.set_ylabel("Statistik CUSUM (nat)", fontsize=8.0, color=SLATE)
    ax2.set_xlabel("Siklus Pengamatan (k)", fontsize=8.0, color=SLATE)
    ax2.set_ylim(-1, 33)
    ax2.set_xlim(0, n - 1)
    ax2.grid(True, color="#E2E8F0", ls="--", lw=0.6)
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)
    ax2.legend(loc="upper left", bbox_to_anchor=(0.22, 0.99), ncol=2, fontsize=6.6, frameon=True, facecolor=WHITE, edgecolor=BORDER)

    fig.tight_layout(pad=0.5)
    save_fig(fig, "fig_b9_cusum.png")


# ===========================================================================
# 14. Backup B11 — Headroom & Adaptive Asymmetry Behavior (Pers. 7–9)
# ===========================================================================
def fig_b11_headroom():
    H_grid = np.linspace(0.02, 0.75, 200)
    beta_0, eps_H = 1.0, 0.05
    beta = beta_0 / (H_grid + eps_H)

    # Illustrative curve of Eq. (8)-(9) trend showing how ln(beta) shifts h_down up and h_up down
    # Reference calibrated midpoint at H=0.35: h_down=10, h_up=36
    ref_b = beta_0 / (0.35 + eps_H)
    h_down = np.clip(10.0 + 3.2 * np.log(beta / ref_b), 2.0, 48.0)
    h_up   = np.clip(36.0 - 11.0 * np.log(beta / ref_b), 12.0, 58.0)
    ratio  = h_up / h_down

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.4, 3.65), dpi=240)
    fig.patch.set_facecolor(WHITE)

    # Panel (a): beta(H) = beta_0 / (H + eps_H)
    ax1.axvspan(2, 15, color=RED_T, alpha=0.55, label="Headroom langka (jam sibuk)")
    ax1.axvspan(40, 75, color=GREEN_T, alpha=0.45, label="Headroom longgar (jam normal)")
    ax1.plot(H_grid * 100, beta, color=PURPLE, lw=2.3, label="β(H) = β₀ / (H + ε_H)")
    ax1.set_xlim(0, 76)
    ax1.set_title("(a) Bobot Kelangkaan Kapasitas β(H) — Pers. (7)", fontsize=8.6, fontweight="bold", color=NAVY, pad=8)
    ax1.set_xlabel("Fraksi Headroom Jalur Sehat H (%)", fontsize=7.8, color=SLATE)
    ax1.set_ylabel("Bobot Kelangkaan β(H)", fontsize=7.8, color=SLATE)
    ax1.grid(True, color="#E2E8F0", ls="--", lw=0.6)
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)
    ax1.legend(loc="upper right", fontsize=7.0, frameon=True)
    ax1.annotate("ε_H > 0 menjaga\nβ(H) tetap berhingga\nsaat H → 0",
                 xy=(3.5, beta[3]), xytext=(19, 10.5),
                 arrowprops=dict(arrowstyle="->", color=RED, lw=1.3),
                 fontsize=7.2, fontweight="bold", color=RED,
                 bbox=dict(boxstyle="round,pad=0.22", fc=WHITE, ec=RED, lw=0.9))

    # Panel (b): Resulting h_down*, h_up*, and narrowing asymmetry ratio
    ax2.axvspan(2, 15, color=RED_T, alpha=0.55)
    ax2.axvspan(40, 75, color=GREEN_T, alpha=0.45)
    ax2.plot(H_grid * 100, h_up, color=GREEN, lw=2.2, label="Ambang pemulihan h↑* (turun saat H menipis)")
    ax2.plot(H_grid * 100, h_down, color=RED, lw=2.2, label="Ambang evakuasi h↓* (naik saat H menipis)")
    ax2.fill_between(H_grid * 100, h_down, h_up, color=AMBER_T, alpha=0.55, label="Lebar asimetri / zona penyangga")
    ax2.set_xlim(0, 76)
    ax2.set_title("(b) Ilustrasi Respons Pasangan Ambang thd Headroom — Pers. (8)–(9)", fontsize=8.4, fontweight="bold", color=NAVY, pad=8)
    ax2.set_xlabel("Fraksi Headroom Jalur Sehat H (%)", fontsize=7.8, color=SLATE)
    ax2.set_ylabel("Nilai Ambang (nat)", fontsize=7.8, color=SLATE)
    ax2.set_ylim(0, 56)
    ax2.grid(True, color="#E2E8F0", ls="--", lw=0.6)
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)
    ax2.legend(loc="upper left", fontsize=6.9, frameon=True)
    ax2.annotate("Asimetri mengecil\notomatis saat H sempit!",
                 xy=(8, 17), xytext=(15, 4.5),
                 arrowprops=dict(arrowstyle="->", color=AMBER, lw=1.4),
                 fontsize=7.2, fontweight="bold", color=AMBER,
                 bbox=dict(boxstyle="round,pad=0.22", fc=WHITE, ec=AMBER, lw=0.9))

    fig.tight_layout(pad=1.0)
    save_fig(fig, "fig_b11_headroom.png")


# ===========================================================================
# 15. Backup B14 — Arsitektur Loop Cepat (6 s) & Loop Lambat (120 s)
# ===========================================================================
def fig_b14_twoloop():
    W, H = 12.0, 4.70
    fig, ax = new_canvas(W, H, bg=WHITE)

    # Fast Loop Band
    rbox(ax, 0.12, 2.52, 11.76, 2.08, fc="#F0FDFA", ec=TEAL, lw=1.6, ls="--", r=0.14, z=1)
    pill(ax, 0.30, 4.24, 4.25, 0.28, "LOOP CEPAT · SETIAP Δt ≈ 6 s (6× /ping BERURUTAN)", fc=TEAL, fs=7.3, z=4)
    ax.text(11.68, 4.38, "Tulis API-SSL hanya bila bucket_map berubah (0 tulis saat stabil)",
            ha="right", va="center", fontsize=7.0, fontweight="bold", color=TEAL, zorder=4)

    fsteps = [
        ("1. /ping API-SSL", "3 WAN × M=2\nrtt, success, bad"),
        ("2. LLR (Pers. 2–3)", "Pola y_k -> ℓ(y_k)\n(q0 terkunci)"),
        ("3. CUSUM (Pers. 4)", "S↓ & S↑ per jalur\nreset keduanya"),
        ("4. Peta Aksi SRLG", "SL -> FO;\nFO -> SL sehat"),
        ("5. Quantizer Q_N", "Remap minimal\n(Pers. 10)"),
        ("6. Aktuator C9", "/mangle/set +\nbaca-balik (ctrl-rw)"),
    ]
    fw = 1.74
    fxs = [0.30 + i * 1.94 for i in range(6)]
    for (t, s), x in zip(fsteps, fxs):
        rbox(ax, x, 2.74, fw, 1.32, fc=WHITE, ec=TEAL, lw=1.3, r=0.09, z=3)
        ax.text(x + fw / 2, 3.92, t, ha="center", va="top", fontsize=7.4, fontweight="bold", color=NAVY, zorder=4)
        ax.text(x + fw / 2, 3.48, s, ha="center", va="top", fontsize=6.6, color=SLATE, zorder=4)
    for i in range(5):
        arr(ax, (fxs[i] + fw, 3.40), (fxs[i + 1], 3.40), color=TEAL, lw=1.5, ms=10, z=4)

    # Slow Loop Band
    rbox(ax, 0.12, 0.14, 7.80, 2.02, fc="#FFFBEB", ec=AMBER, lw=1.6, ls="--", r=0.14, z=1)
    pill(ax, 0.30, 1.80, 5.15, 0.28, "LOOP LAMBAT · SETIAP 120 s (TIDAK UBAH STATUS MAUPUN q0)", fc=AMBER, fs=7.1, z=4)

    ssteps = [
        ("1. Baca RouterOS", "connection_stock (K),\nmangle new (λ),\n/interface (B)"),
        ("2. Estimasi", "Hukum Little L = K/λ,\nG episode, H(t),\nβ(H) [Pers. 7]"),
        ("3. Ambang Baru", "Hitung h↓*(i), h↑*(i)\n[Pers. 8–9],\nclamp [h_min, h_max]"),
    ]
    sw = 2.24
    sxs = [0.30, 2.86, 5.42]
    for (t, s), x in zip(ssteps, sxs):
        rbox(ax, x, 0.30, sw, 1.34, fc=WHITE, ec=AMBER, lw=1.3, r=0.09, z=3)
        ax.text(x + sw / 2, 1.52, t, ha="center", va="top", fontsize=7.6, fontweight="bold", color=NAVY, zorder=4)
        ax.text(x + sw / 2, 1.18, s, ha="center", va="top", fontsize=6.7, color=SLATE, zorder=4)
    arr(ax, (2.54, 0.97), (2.86, 0.97), color=AMBER, lw=1.5, ms=10, z=4)
    arr(ax, (5.10, 0.97), (5.42, 0.97), color=AMBER, lw=1.5, ms=10, z=4)

    # Feedback arrow from Slow Loop step 3 -> Fast Loop step 3 (CUSUM)
    ax.plot([6.54, 6.54, 5.05, 5.05], [1.64, 2.34, 2.34, 2.74], color=BLUE, lw=1.8, ls="--", zorder=5)
    arr(ax, (5.05, 2.48), (5.05, 2.74), color=BLUE, lw=1.8, ms=11, z=5)
    ax.text(5.80, 2.38, "Pasangan (h↓, h↑) baru", ha="center", va="bottom", fontsize=6.8, fontweight="bold", color=BLUE, zorder=6)

    # Right bottom box: Store JSONL & Security/Fail-safe
    rbox(ax, 8.14, 0.14, 3.74, 2.02, fc="#EEF2FF", ec=BLUE, lw=1.5, r=0.14, z=1)
    pill(ax, 8.32, 1.80, 3.38, 0.28, "STORE JSONL + KEAMANAN OPERASI", fc=NAVY, fs=7.1, z=4)
    ax.text(8.32, 1.62, "• Berkas JSONL primer (format collector.py,\n  Tabel 4) + InstanceLock (collector.lock)\n• Protokol: RouterOS API-SSL :8729\n  (REST API tidak dipakai — tak terjangkau)\n• Pisah akun: ctrl-ro (bayangan) vs\n  ctrl-rw (aktif, terbatas mangle PCC)\n• Kontroler mati → data plane fail-static;\n  saklar rollback ke nominal 1:1:1 seketika",
            ha="left", va="top", fontsize=6.7, color=NAVY, zorder=4)

    save_fig(fig, "fig_b14_twoloop.png")


if __name__ == "__main__":
    fig_s1_cover()
    fig_s2_problem()
    fig_s3_concept()
    fig_s4_gap_novelty()
    fig_s5_framework()
    fig_s6_arch_case()
    fig_s7_evidence()
    fig_b3_method_comp()
    fig_b4_pcc_remap()
    fig_b5_isp_srlg()
    fig_b6_obs_pattern()
    fig_b7_rolling_median()
    fig_b9_cusum()
    fig_b11_headroom()
    fig_b14_twoloop()
    print("ALL 15 ASSETS GENERATED SUCCESSFULLY.")
