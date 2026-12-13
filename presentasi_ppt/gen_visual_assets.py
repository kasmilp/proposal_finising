# -*- coding: utf-8 -*-
"""Generator Aset Visual 100% Baru (300 DPI) untuk PPT Visual Storytelling Sempro.

Seluruh diagram arsitektur, ikon perangkat jaringan (MikroTik, Starlink, Fiber Optic,
Server, Database, Pelanggan), flowchart, infografis, dan grafik time-series dibuat
dari nol dengan palet semantik ketat di atas latar belakang putih bersih:
  - Hijau  (#16A34A / #DCFCE7) : Jalur sehat / kondisi normal
  - Merah  (#DC2626 / #FEE2E2) : Degradasi / gangguan / jalur buruk
  - Oranye (#EA580C / #FFEDD5) : Transisi / zona penyangga / peringatan
  - Biru   (#1D4ED8 / #DBEAFE) : Proses kontrol / keputusan / monitoring

Data empiris disinkronkan 100% dengan `proposal_baru.docx` (Tabel 5, 6, 11 & Bab I).
Setiap skenario contoh bukan data empiris diberi label tegas `[ILUSTRASI]`.
"""
import math
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.patches import FancyBboxPatch, Circle, Polygon, Arc, FancyArrowPatch, Wedge
import numpy as np

BASE = os.path.dirname(os.path.abspath(__file__))
OUT_DIR = os.path.join(BASE, "assets_visual")

# Palet Semantik Ketat (Latar Putih Akademik Modern)
BG_WHITE = "#FFFFFF"
INK = "#0F172A"
SLATE = "#475569"
MUTED = "#64748B"
LINE_SOFT = "#CBD5E1"
BG_SOFT = "#F8FAFC"

GREEN = "#16A34A"
GREEN_DARK = "#15803D"
GREEN_PALE = "#DCFCE7"

RED = "#DC2626"
RED_DARK = "#B91C1C"
RED_PALE = "#FEE2E2"

ORANGE = "#EA580C"
ORANGE_DARK = "#C2410C"
ORANGE_PALE = "#FFEDD5"

BLUE = "#1D4ED8"
BLUE_DARK = "#1E40AF"
BLUE_PALE = "#DBEAFE"

plt.rcParams["font.sans-serif"] = ["Segoe UI", "DejaVu Sans"]
plt.rcParams["mathtext.fontset"] = "stix"


# ---------------------------------------------------------------------------
# Pustaka Ikon Perangkat Jaringan Vektor (Digambar Langsung di Axes)
# ---------------------------------------------------------------------------
def box(ax, x, y, w, h, fc=BG_WHITE, ec=LINE_SOFT, lw=1.2, r=0.08, zorder=2, ls="-"):
    p = FancyBboxPatch((x, y), w, h, boxstyle=f"round,pad=0,rounding_size={r}",
                       facecolor=fc, edgecolor=ec, linewidth=lw, linestyle=ls, zorder=zorder)
    ax.add_patch(p)
    return p


def arrow(ax, x1, y1, x2, y2, color=SLATE, lw=1.8, ls="-", rad=0.0, ms=13, zorder=5):
    arr = FancyArrowPatch((x1, y1), (x2, y2),
                          connectionstyle=f"arc3,rad={rad}",
                          arrowstyle="-|>", mutation_scale=ms,
                          color=color, linewidth=lw, linestyle=ls, zorder=zorder)
    ax.add_patch(arr)
    return arr


def icon_starlink(ax, cx, cy, scale=1.0, color=GREEN, label=None, sub=None):
    """Ikon antena parabola/dish Starlink + sinyal satelit LEO."""
    s = scale
    # Tiang & alas
    ax.plot([cx - 0.16*s, cx + 0.16*s], [cy - 0.30*s, cy - 0.30*s], color=INK, lw=2.0*s, zorder=4)
    ax.plot([cx, cx], [cy - 0.30*s, cy - 0.08*s], color=INK, lw=2.0*s, zorder=4)
    # Panel dish miring (polygon)
    dish = Polygon([
        (cx - 0.30*s, cy - 0.02*s),
        (cx + 0.14*s, cy + 0.24*s),
        (cx + 0.22*s, cy + 0.14*s),
        (cx - 0.22*s, cy - 0.12*s),
    ], closed=True, facecolor=BG_WHITE, edgecolor=color, linewidth=2.0*s, zorder=5)
    ax.add_patch(dish)
    # Gelombang sinyal satelit
    for r_arc in (0.18, 0.31):
        arc = Arc((cx + 0.14*s, cy + 0.20*s), r_arc*2*s, r_arc*2*s,
                  angle=0, theta1=10, theta2=85, color=color, lw=1.6*s, zorder=5)
        ax.add_patch(arc)
    # Satelit mini di sudut kanan atas
    sat_x, sat_y = cx + 0.34*s, cy + 0.36*s
    ax.add_patch(patches.Rectangle((sat_x - 0.06*s, sat_y - 0.04*s), 0.12*s, 0.08*s,
                                   fc=color, ec=INK, lw=0.8, zorder=6))
    ax.plot([sat_x - 0.15*s, sat_x + 0.15*s], [sat_y, sat_y], color=color, lw=1.4*s, zorder=5)
    if label:
        ax.text(cx, cy - 0.44*s, label, ha="center", va="top", fontsize=8.1, fontweight="bold", color=INK, zorder=6)
    if sub:
        ax.text(cx, cy - 0.68*s, sub, ha="center", va="top", fontsize=6.9, color=SLATE, zorder=6)


def icon_fiber(ax, cx, cy, scale=1.0, color=GREEN, label=None, sub=None):
    """Ikon Fiber Optic (modem ONT + berkas cahaya serat optik)."""
    s = scale
    # Kotak ONT
    box(ax, cx - 0.34*s, cy - 0.16*s, 0.68*s, 0.30*s, fc=BG_WHITE, ec=color, lw=2.0*s, r=0.05*s, zorder=5)
    # LED status
    for i, lx in enumerate((-0.20, -0.07, 0.06)):
        ax.add_patch(Circle((cx + lx*s, cy - 0.01*s), 0.035*s, fc=color if i < 2 else BLUE, ec="none", zorder=6))
    # Kabel serat melengkung + sinar
    ax.plot([cx - 0.34*s, cx - 0.50*s], [cy, cy], color=color, lw=2.4*s, zorder=4)
    ax.add_patch(Circle((cx + 0.22*s, cy - 0.01*s), 0.05*s, fc=GREEN_PALE, ec=color, lw=1.0, zorder=6))
    # Antena kecil
    ax.plot([cx + 0.22*s, cx + 0.22*s], [cy + 0.14*s, cy + 0.34*s], color=INK, lw=1.6*s, zorder=4)
    ax.text(cx, cy + 0.22*s, "FO", ha="center", va="bottom", fontsize=7.2, fontweight="bold", color=color, zorder=6)
    if label:
        ax.text(cx, cy - 0.28*s, label, ha="center", va="top", fontsize=8.1, fontweight="bold", color=INK, zorder=6)
    if sub:
        ax.text(cx, cy - 0.52*s, sub, ha="center", va="top", fontsize=6.9, color=SLATE, zorder=6)


def icon_mikrotik(ax, cx, cy, scale=1.0, color=BLUE, label=None, sub=None):
    """Ikon Router MikroTik rackmount (RB1100AHx4) dengan port ethernet & panah routing."""
    s = scale
    # Bodi rackmount
    box(ax, cx - 0.52*s, cy - 0.24*s, 1.04*s, 0.48*s, fc=INK, ec=color, lw=2.0*s, r=0.06*s, zorder=5)
    # Strip port ethernet
    for i in range(6):
        px = cx - 0.40*s + i * 0.125*s
        ax.add_patch(patches.Rectangle((px, cy - 0.14*s), 0.085*s, 0.11*s, fc=BG_WHITE, ec=color, lw=0.7, zorder=6))
    # Indikator LED
    ax.add_patch(Circle((cx + 0.38*s, cy + 0.08*s), 0.035*s, fc=GREEN, ec="none", zorder=6))
    ax.add_patch(Circle((cx + 0.38*s, cy - 0.06*s), 0.035*s, fc=ORANGE, ec="none", zorder=6))
    # Badge label kecil di bodi
    ax.text(cx - 0.06*s, cy + 0.09*s, "MikroTik", ha="center", va="center", fontsize=7.0*min(1.15, s),
            fontweight="bold", color=BG_WHITE, zorder=6)
    if label:
        ax.text(cx, cy - 0.34*s, label, ha="center", va="top", fontsize=8.4, fontweight="bold", color=INK, zorder=6)
    if sub:
        ax.text(cx, cy - 0.52*s, sub, ha="center", va="top", fontsize=7.0, color=SLATE, zorder=6)


def icon_server(ax, cx, cy, scale=1.0, color=BLUE, label=None, sub=None):
    """Ikon Server Kontroler Eksternal (tower/rack 3 unit)."""
    s = scale
    for k, dy in enumerate((0.18, 0.0, -0.18)):
        box(ax, cx - 0.36*s, cy + dy*s - 0.07*s, 0.72*s, 0.14*s, fc=BLUE_PALE, ec=color, lw=1.4*s, r=0.03*s, zorder=5)
        ax.add_patch(Circle((cx - 0.26*s, cy + dy*s), 0.025*s, fc=GREEN if k == 0 else color, ec="none", zorder=6))
        ax.plot([cx - 0.14*s, cx + 0.26*s], [cy + dy*s, cy + dy*s], color=color, lw=1.2*s, zorder=6)
    if label:
        ax.text(cx, cy - 0.34*s, label, ha="center", va="top", fontsize=8.2, fontweight="bold", color=INK, zorder=6)
    if sub:
        ax.text(cx, cy - 0.52*s, sub, ha="center", va="top", fontsize=7.0, color=SLATE, zorder=6)


def icon_database(ax, cx, cy, scale=1.0, color=BLUE, label=None, sub=None):
    """Ikon Basis Data silinder (JSONL deret waktu)."""
    s = scale
    w, h = 0.66*s, 0.46*s
    ax.add_patch(patches.Rectangle((cx - w/2, cy - h/2), w, h, fc=BLUE_PALE, ec=color, lw=1.5*s, zorder=4))
    top_e = patches.Ellipse((cx, cy + h/2), w, 0.16*s, fc=BG_WHITE, ec=color, lw=1.5*s, zorder=6)
    bot_e = patches.Ellipse((cx, cy - h/2), w, 0.16*s, fc=BLUE_PALE, ec=color, lw=1.5*s, zorder=4)
    mid_e = Arc((cx, cy + 0.08*s), w, 0.13*s, angle=0, theta1=180, theta2=360, color=color, lw=1.0*s, zorder=5)
    ax.add_patch(bot_e)
    ax.add_patch(top_e)
    ax.add_patch(mid_e)
    ax.text(cx, cy - 0.10*s, "JSONL", ha="center", va="center", fontsize=6.2*min(1.15, s), fontweight="bold", color=BLUE_DARK, zorder=6)
    if label:
        ax.text(cx, cy - 0.37*s, label, ha="center", va="top", fontsize=7.9, fontweight="bold", color=INK, zorder=6)
    if sub:
        ax.text(cx, cy - 0.58*s, sub, ha="center", va="top", fontsize=6.7, color=SLATE, zorder=6)


def icon_clients(ax, cx, cy, scale=1.0, color=GREEN, label=None, sub=None):
    """Ikon perangkat pelanggan (laptop + smartphone)."""
    s = scale
    # Laptop
    box(ax, cx - 0.38*s, cy - 0.04*s, 0.48*s, 0.30*s, fc=BG_WHITE, ec=INK, lw=1.6*s, r=0.03*s, zorder=5)
    box(ax, cx - 0.33*s, cy + 0.01*s, 0.38*s, 0.20*s, fc=GREEN_PALE if color == GREEN else RED_PALE, ec="none", r=0.01*s, zorder=5)
    ax.plot([cx - 0.44*s, cx + 0.16*s], [cy - 0.08*s, cy - 0.08*s], color=INK, lw=2.4*s, zorder=6)
    # Smartphone
    box(ax, cx + 0.20*s, cy - 0.10*s, 0.20*s, 0.34*s, fc=BG_WHITE, ec=INK, lw=1.5*s, r=0.04*s, zorder=5)
    box(ax, cx + 0.23*s, cy - 0.03*s, 0.14*s, 0.21*s, fc=GREEN_PALE if color == GREEN else RED_PALE, ec="none", r=0.01*s, zorder=5)
    if label:
        ax.text(cx, cy - 0.24*s, label, ha="center", va="top", fontsize=8.2, fontweight="bold", color=INK, zorder=6)
    if sub:
        ax.text(cx, cy - 0.42*s, sub, ha="center", va="top", fontsize=7.0, color=SLATE, zorder=6)


def badge_ilustrasi(ax, x, y, text="ILUSTRASI SKENARIO", fc=ORANGE_PALE, ec=ORANGE, tc=ORANGE_DARK):
    ax.text(x, y, text, fontsize=7.2, fontweight="bold", color=tc,
            bbox=dict(boxstyle="round,pad=0.3", facecolor=fc, edgecolor=ec, lw=1.0), zorder=10)


# ===========================================================================
# ASSET 01 (Slide 1): Hero Mini-Topologi Cover
# ===========================================================================
def gen_01_cover_hero():
    path = os.path.join(OUT_DIR, "fig01_cover_hero.png")
    fig, ax = plt.subplots(figsize=(5.6, 5.4), dpi=300)
    fig.patch.set_facecolor(BG_WHITE)
    ax.set_facecolor(BG_WHITE)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 9.6)
    ax.axis("off")

    # Frame halus
    box(ax, 0.2, 0.2, 9.6, 9.2, fc=BG_SOFT, ec=LINE_SOFT, lw=1.2, r=0.25, zorder=1)
    ax.text(5.0, 8.95, "ARSITEKTUR KENDALI ADAPTIF MULTI-WAN", ha="center", va="center",
            fontsize=9.2, fontweight="bold", color=BLUE_DARK)

    # 3 ISP di atas
    icon_fiber(ax, 1.9, 7.35, scale=1.15, color=GREEN, label="Fiber Optic", sub="WAN1 · Sehat")
    icon_starlink(ax, 5.0, 7.35, scale=1.15, color=RED, label="Starlink A", sub="WAN2 · Degradasi")
    icon_starlink(ax, 8.1, 7.35, scale=1.15, color=ORANGE, label="Starlink B", sub="WAN3 · SRLG")

    # Garis SRLG mengelilingi 2 Starlink
    box(ax, 3.65, 6.20, 5.75, 2.22, fc="none", ec=ORANGE, lw=1.3, r=0.18, ls="--", zorder=2)
    ax.text(6.52, 8.22, "Shared Risk Link Group (SRLG)", ha="center", va="center",
            fontsize=7.3, fontweight="bold", color=ORANGE_DARK,
            bbox=dict(boxstyle="round,pad=0.2", fc=ORANGE_PALE, ec=ORANGE, lw=0.8))

    # MikroTik di tengah
    icon_mikrotik(ax, 5.0, 5.05, scale=1.32, color=BLUE, label="MikroTik PCC", sub="RB1100AHx4")

    # Panah ISP -> MikroTik
    arrow(ax, 1.9, 6.45, 4.25, 5.45, color=GREEN, lw=2.4)
    arrow(ax, 5.0, 6.32, 5.0, 5.52, color=RED, lw=2.0, ls="--")
    arrow(ax, 8.1, 6.32, 5.75, 5.45, color=ORANGE, lw=2.0)

    # Kontroler Eksternal + DB di kiri bawah (Biru)
    box(ax, 0.55, 0.55, 4.35, 2.60, fc=BLUE_PALE, ec=BLUE, lw=1.5, r=0.18, zorder=2)
    ax.text(2.72, 2.90, "Kontroler Eksternal (API-SSL)", ha="center", va="center",
            fontsize=8.2, fontweight="bold", color=BLUE_DARK)
    icon_server(ax, 1.55, 1.92, scale=1.02, color=BLUE, label="CUSUM +\nAmbang Adaptif")
    icon_database(ax, 3.78, 1.92, scale=1.02, color=BLUE, label="Log Metrik\n& Headroom")
    arrow(ax, 2.1, 1.92, 3.22, 1.92, color=BLUE, lw=1.4)

    # Panah 2 arah MikroTik <-> Kontroler (rute bersih di kiri kotak MikroTik, nol tumpang tindih!)
    arrow(ax, 4.20, 5.08, 2.15, 3.22, color=BLUE, lw=1.9, rad=0.22)
    arrow(ax, 2.75, 3.22, 4.20, 4.86, color=BLUE, lw=1.9, rad=-0.12)
    ax.text(1.55, 4.48, "Loss, RTT,\nStok NAT", ha="center", va="center", fontsize=7.2, fontweight="bold", color=BLUE_DARK)
    ax.text(3.72, 3.65, "Rasio\nPCC", ha="center", va="center", fontsize=7.2, fontweight="bold", color=BLUE_DARK)

    # Pelanggan di kanan bawah (Hijau)
    box(ax, 5.35, 0.55, 4.05, 2.60, fc=GREEN_PALE, ec=GREEN, lw=1.5, r=0.18, zorder=2)
    ax.text(7.37, 2.90, "Pelanggan RT/RW Net", ha="center", va="center",
            fontsize=8.2, fontweight="bold", color=GREEN_DARK)
    icon_clients(ax, 7.37, 1.85, scale=1.30, color=GREEN, label="Koneksi Terjaga", sub="QoS stabil · minim remap")
    arrow(ax, 5.82, 4.95, 7.45, 3.22, color=GREEN, lw=2.4, rad=-0.18)

    plt.tight_layout(pad=0.05)
    fig.savefig(path, dpi=300, facecolor=BG_WHITE)
    plt.close(fig)
    return path


# ===========================================================================
# ASSET 02 (Slide 2): Topologi Multi-WAN + Mekanisme Kerja PCC Statis
# ===========================================================================
def gen_02_topologi_pcc_statis():
    path = os.path.join(OUT_DIR, "fig02_topologi_pcc_statis.png")
    fig, (axL, axR) = plt.subplots(1, 2, figsize=(12.2, 4.95), dpi=300, gridspec_kw={"width_ratios": [1.0, 1.15]})
    fig.patch.set_facecolor(BG_WHITE)

    # --- PANEL KIRI: TOPOLOGI MULTI-WAN ---
    axL.set_facecolor(BG_WHITE)
    axL.set_xlim(0, 10)
    axL.set_ylim(0, 8.6)
    axL.axis("off")
    box(axL, 0.15, 0.15, 9.7, 8.3, fc=BG_SOFT, ec=LINE_SOFT, lw=1.2, r=0.22, zorder=1)
    axL.text(5.0, 8.05, "A. Topologi Multi-WAN Lokasi Penelitian (RT/RW Net)", ha="center", va="center",
             fontsize=9.8, fontweight="bold", color=INK)

    # 3 jalur WAN
    icon_fiber(axL, 1.85, 6.45, scale=1.15, color=GREEN, label="FO (IndiHome)", sub="ether3-ISP-C · ≤82 Mbps")
    icon_starlink(axL, 5.15, 6.45, scale=1.15, color=GREEN, label="Starlink A (LEO)", sub="ether1-ISP-A · Gen 4")
    icon_starlink(axL, 8.15, 6.45, scale=1.15, color=GREEN, label="Starlink B (LEO)", sub="ether2-ISP-B · Gen 4")

    # SRLG dashed box
    box(axL, 3.80, 5.30, 5.75, 2.25, fc="none", ec=ORANGE, lw=1.3, ls="--", r=0.15, zorder=2)
    axL.text(6.67, 7.36, "Berbagi Cuaca & Konstelasi (SRLG)", ha="center", va="center",
             fontsize=7.3, fontweight="bold", color=ORANGE_DARK,
             bbox=dict(boxstyle="round,pad=0.18", fc=ORANGE_PALE, ec=ORANGE, lw=0.8))

    # MikroTik
    icon_mikrotik(axL, 5.0, 4.10, scale=1.35, color=BLUE, label="MikroTik RB1100AHx4 (RouterOS 7.22.2)",
                  sub="Menjalankan PCC Statis 1 : 1 : 1 + NAT")

    arrow(axL, 1.85, 5.55, 4.20, 4.55, color=GREEN, lw=2.2)
    arrow(axL, 5.15, 5.45, 5.05, 4.60, color=GREEN, lw=2.2)
    arrow(axL, 8.15, 5.45, 5.80, 4.55, color=GREEN, lw=2.2)

    # Switch + Pelanggan
    box(axL, 3.5, 2.02, 3.0, 0.54, fc=BG_WHITE, ec=SLATE, lw=1.2, r=0.08, zorder=4)
    axL.text(5.0, 2.29, "Switch LAN 24-Port", ha="center", va="center", fontsize=8.2, fontweight="bold", color=INK, zorder=5)
    arrow(axL, 5.0, 3.12, 5.0, 2.59, color=INK, lw=1.8)

    icon_clients(axL, 2.4, 1.05, scale=1.05, color=GREEN, label="Pelanggan Rumah")
    icon_clients(axL, 7.6, 1.05, scale=1.05, color=GREEN, label="Klien Uji QoS")
    arrow(axL, 4.1, 2.00, 2.6, 1.48, color=GREEN, lw=1.8)
    arrow(axL, 5.9, 2.00, 7.4, 1.48, color=GREEN, lw=1.8)

    # --- PANEL KANAN: MEKANISME KERJA PCC STATIS ---
    axR.set_facecolor(BG_WHITE)
    axR.set_xlim(0, 11.2)
    axR.set_ylim(0, 8.6)
    axR.axis("off")
    box(axR, 0.15, 0.15, 10.9, 8.3, fc=BG_SOFT, ec=LINE_SOFT, lw=1.2, r=0.22, zorder=1)
    axR.text(4.8, 8.05, "B. Mekanisme Kerja PCC Statis (Hashing → Bucket → Gateway)", ha="center", va="center",
             fontsize=9.6, fontweight="bold", color=INK)
    badge_ilustrasi(axR, 9.15, 7.93, "ILUSTRASI")

    # Step 1: Koneksi Baru
    box(axR, 0.45, 5.45, 2.35, 1.75, fc=BG_WHITE, ec=BLUE, lw=1.5, r=0.14, zorder=3)
    axR.text(1.62, 6.85, "1. Koneksi Baru", ha="center", va="center", fontsize=8.4, fontweight="bold", color=BLUE_DARK)
    axR.text(1.62, 6.18, "Src IP, Src Port\nDst IP, Dst Port\n(TCP / UDP)", ha="center", va="center", fontsize=7.6, color=SLATE)

    # Step 2: Fungsi Hash
    box(axR, 3.35, 5.45, 2.45, 1.75, fc=BLUE_PALE, ec=BLUE, lw=1.6, r=0.14, zorder=3)
    axR.text(4.57, 6.85, "2. Klasifikasi Hash", ha="center", va="center", fontsize=8.4, fontweight="bold", color=BLUE_DARK)
    axR.text(4.57, 6.15, "hash(atribut) mod N\nN = 3 kelompok\n(menjaga urutan TCP)", ha="center", va="center", fontsize=7.6, color=INK)

    arrow(axR, 2.82, 6.32, 3.32, 6.32, color=BLUE, lw=2.0)

    # Step 3: 3 Bucket (3/0, 3/1, 3/2)
    buckets = [
        ("Bucket 3/0", "Routing Mark → FO", 6.50, GREEN, GREEN_PALE),
        ("Bucket 3/1", "Routing Mark → SL-A", 4.70, GREEN, GREEN_PALE),
        ("Bucket 3/2", "Routing Mark → SL-B", 2.90, GREEN, GREEN_PALE),
    ]
    for bname, bmark, by, bc, bbg in buckets:
        box(axR, 6.45, by, 1.80, 1.15, fc=BLUE_PALE, ec=BLUE, lw=1.3, r=0.12, zorder=3)
        axR.text(7.35, by + 0.78, bname, ha="center", va="center", fontsize=8.3, fontweight="bold", color=BLUE_DARK)
        axR.text(7.35, by + 0.34, "Porsi 1/3", ha="center", va="center", fontsize=7.4, color=SLATE)

        box(axR, 8.75, by, 1.98, 1.15, fc=bbg, ec=bc, lw=1.4, r=0.12, zorder=3)
        axR.text(9.74, by + 0.72, bmark.split("→ ")[1], ha="center", va="center", fontsize=8.4, fontweight="bold", color=GREEN_DARK)
        axR.text(9.74, by + 0.30, "Gateway Tetap", ha="center", va="center", fontsize=7.2, color=SLATE)

        arrow(axR, 5.82, 6.20, 6.42, by + 0.58, color=BLUE, lw=1.7)
        arrow(axR, 8.27, by + 0.58, 8.72, by + 0.58, color=bc, lw=1.9)

    # Kotak Penekanan Komitmen NAT (Kunci Masalah!)
    box(axR, 0.45, 0.45, 10.28, 2.10, fc=ORANGE_PALE, ec=ORANGE, lw=1.6, r=0.16, zorder=3)
    axR.text(0.70, 2.22, "SIFAT KRITIS: KOMITMEN PER-KONEKSI (NAT PINNING)", ha="left", va="center",
             fontsize=8.4, fontweight="bold", color=ORANGE_DARK)
    axR.text(0.70, 1.28,
             "• Tabel NAT menambatkan setiap sesi pada gateway awalnya sampai selesai (menjaga urutan paket TCP).\n"
             "• Perubahan rasio PCC HANYA memengaruhi koneksi baru; sesi yang telanjur di jalur buruk tetap di sana.\n"
             "• Pada PCC statis (1:1:1), router tidak mengevaluasi jalur → jalur rusak tetap menerima 1/3 koneksi baru!",
             ha="left", va="center", fontsize=7.25, color=INK, linespacing=1.38)

    plt.tight_layout(pad=0.25)
    fig.savefig(path, dpi=300, facecolor=BG_WHITE)
    plt.close(fig)
    return path


# ===========================================================================
# ASSET 03 (Slide 3): Normal vs Degradasi — PCC Statis vs PCC Dinamis
# ===========================================================================
def gen_03_statis_vs_dinamis():
    path = os.path.join(OUT_DIR, "fig03_statis_vs_dinamis.png")
    fig, axes = plt.subplots(1, 3, figsize=(12.2, 4.95), dpi=300)
    fig.patch.set_facecolor(BG_WHITE)

    titles = [
        ("1. Kondisi Normal (Sehat)", GREEN, GREEN_PALE),
        ("2. Degradasi pada PCC Statis", RED, RED_PALE),
        ("3. Degradasi pada PCC Dinamis (Usulan)", BLUE, BLUE_PALE),
    ]

    for idx, (ax, (ttl, col, pale)) in enumerate(zip(axes, titles)):
        ax.set_facecolor(BG_WHITE)
        ax.set_xlim(0, 10)
        ax.set_ylim(0, 10.5)
        ax.axis("off")

        box(ax, 0.15, 0.15, 9.7, 10.2, fc=BG_SOFT, ec=col, lw=1.6, r=0.22, zorder=1)
        box(ax, 0.15, 9.45, 9.7, 0.90, fc=col, ec=col, lw=1.0, r=0.18, zorder=2)
        ax.text(5.0, 9.90, ttl, ha="center", va="center", fontsize=9.2, fontweight="bold", color=BG_WHITE, zorder=3)

        # 3 WAN
        c_fo = GREEN
        c_sla = GREEN if idx == 0 else RED
        c_slb = GREEN if idx == 0 else ORANGE

        icon_fiber(ax, 1.85, 8.10, scale=0.95, color=c_fo, label="FO", sub="Sehat")
        icon_starlink(ax, 5.00, 8.10, scale=0.95, color=c_sla, label="SL-A", sub=("Sehat" if idx == 0 else "Loss / RTT↑"))
        icon_starlink(ax, 8.15, 8.10, scale=0.95, color=c_slb, label="SL-B", sub=("Sehat" if idx == 0 else "Risiko SRLG"))

        # MikroTik
        icon_mikrotik(ax, 5.0, 4.85, scale=1.18, color=BLUE, label="PCC MikroTik")

        if idx == 0:
            # Normal 1:1:1
            arrow(ax, 4.2, 5.35, 1.9, 7.15, color=GREEN, lw=2.2, zorder=4)
            arrow(ax, 5.0, 5.38, 5.0, 7.10, color=GREEN, lw=2.2, zorder=4)
            arrow(ax, 5.8, 5.35, 8.1, 7.10, color=GREEN, lw=2.2, zorder=4)
            ax.text(2.55, 6.28, "1/3", ha="center", fontsize=8.3, fontweight="bold", color=GREEN_DARK,
                    bbox=dict(boxstyle="round,pad=0.2", fc=GREEN_PALE, ec=GREEN), zorder=8)
            ax.text(5.0, 6.28, "1/3", ha="center", fontsize=8.3, fontweight="bold", color=GREEN_DARK,
                    bbox=dict(boxstyle="round,pad=0.2", fc=GREEN_PALE, ec=GREEN), zorder=8)
            ax.text(7.45, 6.28, "1/3", ha="center", fontsize=8.3, fontweight="bold", color=GREEN_DARK,
                    bbox=dict(boxstyle="round,pad=0.2", fc=GREEN_PALE, ec=GREEN), zorder=8)
            icon_clients(ax, 5.0, 2.35, scale=1.15, color=GREEN, label="Semua Klien Lancar", sub="Rasio 1 : 1 : 1 optimal")
            arrow(ax, 5.0, 3.25, 5.0, 4.18, color=GREEN, lw=2.0)

        elif idx == 1:
            # Statis saat degradasi: tetap 1/3 ke SL-A merah!
            arrow(ax, 4.2, 5.35, 1.9, 7.15, color=GREEN, lw=2.2, zorder=4)
            arrow(ax, 5.0, 5.38, 5.0, 7.10, color=RED, lw=2.6, zorder=4)
            arrow(ax, 5.8, 5.35, 8.1, 7.10, color=ORANGE, lw=2.0, zorder=4)
            ax.text(2.55, 6.28, "1/3", ha="center", fontsize=8.3, fontweight="bold", color=GREEN_DARK,
                    bbox=dict(boxstyle="round,pad=0.2", fc=GREEN_PALE, ec=GREEN), zorder=8)
            ax.text(5.0, 6.28, "1/3 TETAP!", ha="center", fontsize=7.8, fontweight="bold", color=RED_DARK,
                    bbox=dict(boxstyle="round,pad=0.2", fc=RED_PALE, ec=RED), zorder=8)
            ax.text(7.45, 6.28, "1/3", ha="center", fontsize=8.3, fontweight="bold", color=ORANGE_DARK,
                    bbox=dict(boxstyle="round,pad=0.2", fc=ORANGE_PALE, ec=ORANGE), zorder=8)
            icon_clients(ax, 5.0, 2.35, scale=1.15, color=RED, label="33% Koneksi Terjebak!", sub="Lag, putus, tertambat NAT")
            arrow(ax, 5.0, 3.25, 5.0, 4.18, color=RED, lw=2.2)
            box(ax, 0.55, 0.42, 8.9, 0.92, fc=RED_PALE, ec=RED, lw=1.2, r=0.12)
            ax.text(5.0, 0.88, "Rasio buta kualitas → paparan E tinggi,\nQoS klien merosot sepanjang umur koneksi.",
                    ha="center", va="center", fontsize=7.5, fontweight="bold", color=RED_DARK)

        else:
            # Dinamis (Usulan): Kontroler biru ubah 3/1 ke FO (2/3 FO, 0 SL-A, 1/3 SL-B)
            arrow(ax, 4.1, 5.35, 1.9, 7.15, color=GREEN, lw=3.0, zorder=4)
            ax.plot([5.0, 5.0], [5.42, 7.05], color=RED, lw=1.4, ls=":", zorder=3)
            ax.text(5.0, 6.28, "0 (EVAKUASI)", ha="center", fontsize=7.4, fontweight="bold", color=RED_DARK,
                    bbox=dict(boxstyle="round,pad=0.2", fc=RED_PALE, ec=RED), zorder=8)
            arrow(ax, 5.8, 5.35, 8.1, 7.10, color=ORANGE, lw=2.0, zorder=4)
            ax.text(2.45, 6.28, "2/3 FO!", ha="center", fontsize=8.2, fontweight="bold", color=GREEN_DARK,
                    bbox=dict(boxstyle="round,pad=0.2", fc=GREEN_PALE, ec=GREEN), zorder=8)
            ax.text(7.55, 6.28, "1/3", ha="center", fontsize=8.2, fontweight="bold", color=ORANGE_DARK,
                    bbox=dict(boxstyle="round,pad=0.2", fc=ORANGE_PALE, ec=ORANGE), zorder=8)

            # Kontroler biru di kiri bawah
            box(ax, 0.55, 1.95, 3.75, 1.62, fc=BLUE_PALE, ec=BLUE, lw=1.4, r=0.14)
            ax.text(2.42, 3.22, "Kontroler Adaptif", ha="center", va="center", fontsize=7.8, fontweight="bold", color=BLUE_DARK)
            ax.text(2.42, 2.52, "CUSUM + Headroom\n→ Alihkan SL-A ke FO\n(hindari SL-B SRLG)", ha="center", va="center", fontsize=7.0, color=INK)
            arrow(ax, 2.90, 3.60, 4.30, 4.78, color=BLUE, lw=2.0, rad=-0.12)

            icon_clients(ax, 7.35, 2.65, scale=1.05, color=GREEN, label="Klien Baru Aman", sub="1 remap · sesi lama utuh")
            arrow(ax, 6.85, 3.52, 5.65, 4.72, color=GREEN, lw=2.0, rad=0.12)

            box(ax, 0.55, 0.42, 8.9, 0.92, fc=GREEN_PALE, ec=GREEN, lw=1.2, r=0.12)
            ax.text(5.0, 0.88, "Paparan E ditekan & osilasi F diredam tanpa\nmembuang kapasitas sehat saat jam sibuk.",
                    ha="center", va="center", fontsize=7.5, fontweight="bold", color=GREEN_DARK)

        if idx == 0:
            box(ax, 0.55, 0.42, 8.9, 0.92, fc=GREEN_PALE, ec=GREEN, lw=1.2, r=0.12)
            ax.text(5.0, 0.88, "Ketiga jalur sehat: pembagian merata 1:1:1\nmemanfaatkan total bandwidth agregat.",
                    ha="center", va="center", fontsize=7.5, fontweight="bold", color=GREEN_DARK)

    fig.text(0.985, 0.985, "ILUSTRASI SKENARIO", ha="right", va="top", fontsize=7.5, fontweight="bold",
             color=ORANGE_DARK, bbox=dict(boxstyle="round,pad=0.25", fc=ORANGE_PALE, ec=ORANGE, lw=0.9))

    plt.tight_layout(pad=0.35)
    fig.savefig(path, dpi=300, facecolor=BG_WHITE)
    plt.close(fig)
    return path


# ===========================================================================
# ASSET 04 (Slide 4): Grafik Data Empiris Studi Pendahuluan (100% Data Proposal)
# ===========================================================================
def gen_04_data_pendahuluan():
    path = os.path.join(OUT_DIR, "fig04_data_pendahuluan.png")
    fig, (ax1, ax2, ax3) = plt.subplots(1, 3, figsize=(12.2, 4.65), dpi=300)
    fig.patch.set_facecolor(BG_WHITE)

    # Panel 1: Beban Total vs Kapasitas FO (Malam 25 Nov) + Fakta SRLG
    cats = ["Puncak FO\nTeramati", "Rerata Beban\nTotal WAN", "Puncak Beban\nTotal WAN"]
    vals = [82, 110, 174]
    cols = [GREEN, ORANGE, RED]
    bars = ax1.bar(cats, vals, color=cols, width=0.55, edgecolor="none", zorder=3)
    ax1.axhline(82, color=GREEN_DARK, ls="--", lw=1.2, zorder=2)
    for b, v, c in zip(bars, vals, cols):
        ax1.text(b.get_x() + b.get_width()/2, v + 4, f"{v} Mbps", ha="center", va="bottom",
                 fontsize=8.6, fontweight="bold", color=c)
    ax1.set_ylim(0, 215)
    ax1.set_ylabel("Throughput (Mbps)", fontsize=8.6, fontweight="bold", color=INK)
    ax1.set_title("A. FO Saja Tidak Cukup (25 Nov)\n+ SRLG Starlink = 0,64 (86× dasar)", fontsize=9.2, fontweight="bold", color=INK, pad=8)
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)
    ax1.grid(axis="y", ls="--", alpha=0.35, color=LINE_SOFT, zorder=0)
    ax1.tick_params(labelsize=8.0, colors=SLATE)
    ax1.text(1.0, 195, "FO juga rusak:\n57% siklus buruk (17–18 Nov)", ha="center", va="center",
             fontsize=7.3, fontweight="bold", color=ORANGE_DARK,
             bbox=dict(boxstyle="round,pad=0.28", fc=ORANGE_PALE, ec=ORANGE, lw=0.9))

    # Panel 2: Replay Sesi 13 Nov (Degradasi Nyata) — Paparan E & Frekuensi F
    rules = ["PCC\nStatis", "k-Sampel\nBerturut", "CUSUM\nSimetris", "CUSUM\nAsim. 4×"]
    E_13 = [6.62, 6.24, 1.53, 0.18]
    F_13 = [0.0, 55.0, 16.9, 1.6]
    x = np.arange(len(rules))
    b2 = ax2.bar(x, E_13, width=0.52, color=[RED, ORANGE, BLUE, GREEN], zorder=3)
    for bi, (v, fval) in enumerate(zip(E_13, F_13)):
        vs = f"{v:.2f}".replace(".", ",")
        fs = f"{fval:.1f}".replace(".", ",")
        if v < 0.8:
            ax2.text(bi, v + 0.18, f"E={vs}%\n(F={fs}/j)", ha="center", va="bottom",
                     fontsize=7.6, fontweight="bold", color=GREEN_DARK)
        else:
            ax2.text(bi, v + 0.18, f"E={vs}%", ha="center", va="bottom", fontsize=7.8, fontweight="bold", color=INK)
            if fval > 0:
                ax2.text(bi, v/2, f"F={fs}/j", ha="center", va="center", fontsize=7.2, fontweight="bold", color=BG_WHITE)
    ax2.set_xticks(x)
    ax2.set_xticklabels(rules, fontsize=7.8, color=INK)
    ax2.set_ylim(0, 8.2)
    ax2.set_ylabel("Paparan Jalur Buruk E (%)", fontsize=8.6, fontweight="bold", color=INK)
    ax2.set_title("B. Replay Degradasi Nyata (13 Nov)\nAsimetri 4× Tekan E & F Drastis", fontsize=9.2, fontweight="bold", color=INK, pad=8)
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)
    ax2.grid(axis="y", ls="--", alpha=0.35, color=LINE_SOFT, zorder=0)

    # Panel 3: Dilema Sesi 25 Nov (Episode Singkat) & 19 Sesi (106 Jam)
    # Tampilkan pertukaran E vs U pada sesi 25 Nov (simetris vs 4x vs 8x)
    ras = ["Statis\n1:1:1", "CUSUM\nSimetris", "Asim.\n4×", "Asim.\n8×"]
    E_25 = [1.71, 1.69, 1.60, 1.52]
    U_25 = [0.0, 3.2, 12.0, 21.0]
    x3 = np.arange(len(ras))
    w3 = 0.36
    ax3.bar(x3 - w3/2, E_25, w3, color=RED, label="Paparan E (%)", zorder=3)
    ax3_r = ax3.twinx()
    ax3_r.bar(x3 + w3/2, U_25, w3, color=ORANGE, alpha=0.88, label="Kapasitas Tertahan U (%)", zorder=3)
    for i, (ev, uv) in enumerate(zip(E_25, U_25)):
        ax3.text(i - w3/2, ev + 0.05, f"{ev:.2f}%".replace(".", ","), ha="center", va="bottom", fontsize=7.2, fontweight="bold", color=RED_DARK)
        if uv > 0:
            ax3_r.text(i + w3/2, uv + 0.6, f"{uv:.1f}%".replace(".", ","), ha="center", va="bottom", fontsize=7.2, fontweight="bold", color=ORANGE_DARK)
    ax3.set_xticks(x3)
    ax3.set_xticklabels(ras, fontsize=7.8, color=INK)
    ax3.set_ylim(0, 2.35)
    ax3_r.set_ylim(0, 26.5)
    ax3.set_ylabel("Paparan E (%)", fontsize=8.4, fontweight="bold", color=RED_DARK)
    ax3_r.set_ylabel("Kapasitas Tertahan U (%)", fontsize=8.4, fontweight="bold", color=ORANGE_DARK)
    ax3.set_title("C. Dilema Episode Singkat (25 Nov)\nAsimetri Tetap 8× Tahan 21% Kapasitas!", fontsize=9.2, fontweight="bold", color=INK, pad=8)
    ax3.spines["top"].set_visible(False)
    ax3_r.spines["top"].set_visible(False)
    ax3.grid(axis="y", ls="--", alpha=0.30, color=LINE_SOFT, zorder=0)
    # Legend gabungan
    h1, l1 = ax3.get_legend_handles_labels()
    h2, l2 = ax3_r.get_legend_handles_labels()
    ax3.legend(h1 + h2, l1 + l2, frameon=False, fontsize=7.3, loc="upper left")

    plt.tight_layout(pad=1.0)
    fig.savefig(path, dpi=300, facecolor=BG_WHITE)
    plt.close(fig)
    return path


# ===========================================================================
# ASSET 05 (Slide 5): Perbandingan Metode & Flowchart Alasan Memilih CUSUM
# ===========================================================================
def gen_05_perbandingan_metode():
    path = os.path.join(OUT_DIR, "fig05_perbandingan_metode.png")
    fig, ax = plt.subplots(figsize=(12.2, 4.95), dpi=300)
    fig.patch.set_facecolor(BG_WHITE)
    ax.set_facecolor(BG_WHITE)
    ax.set_xlim(0, 12.2)
    ax.set_ylim(0, 5.2)
    ax.axis("off")

    # 4 Kartu Mekanisme Metode (kiri -> kanan)
    cards = [
        ("1. Skoring Multi-Kriteria", "SAW / AHP / TOPSIS", RED, RED_PALE,
         "Menilai sampel sesaat\n(tanpa memori waktu)",
         "[-] 1 lonjakan sesaat\n     langsung memicu flapping",
         "Wang & Kuo (2013)"),
        ("2. Prediksi ML / ANN", "Dynamic Hub / Regresi", ORANGE, ORANGE_PALE,
         "Latih model dari data\ncuaca & trafik berlabel",
         "[-] Data besar & berat;\n     daya prediksi LEO terbatas",
         "Boeckenholt (2024); Ali (2025)"),
        ("3. Failover Berbasis Hitungan", "k-Sampel / Timer SD-WAN", ORANGE, ORANGE_PALE,
         "Hitung k sampel buruk\n+ hold-down timer tetap",
         "[-] Tidak menimbang bobot\n     bukti; ambang heuristik",
         "Fu (2024); Troia (2025)"),
        ("4. Deteksi Sekuensial", "CUSUM Dua Arah (Dipilih)", GREEN, GREEN_PALE,
         "Akumulasi bobot LLR\n(degradasi & pemulihan)",
         "[+] Optimal Lorden (ARL–\n     tunda) & ringan (O(1))",
         "Page (1954); Lorden (1971)"),
    ]

    cw = 2.76
    gap = 0.28
    for i, (ttl, sub, col, pale, mek, pros, cit) in enumerate(cards):
        cx = 0.16 + i * (cw + gap)
        box(ax, cx, 1.95, cw, 3.05, fc=BG_WHITE, ec=col, lw=(2.2 if i == 3 else 1.3), r=0.14, zorder=2)
        box(ax, cx, 4.38, cw, 0.62, fc=col, ec=col, lw=1.0, r=0.12, zorder=3)
        ax.text(cx + cw/2, 4.78, ttl, ha="center", va="center", fontsize=8.4, fontweight="bold", color=BG_WHITE, zorder=4)
        ax.text(cx + cw/2, 4.52, sub, ha="center", va="center", fontsize=7.2, color=BG_WHITE, zorder=4)

        # Mini diagram sinyal di dalam tiap kartu
        mx0, my0, mw, mh = cx + 0.18, 3.40, cw - 0.36, 0.82
        box(ax, mx0, my0, mw, mh, fc=pale, ec="none", r=0.08, zorder=3)
        xs = np.linspace(mx0 + 0.12, mx0 + mw - 0.12, 18)
        if i == 0:
            ys = my0 + mh * np.array([0.25, 0.78, 0.22, 0.80, 0.30, 0.75, 0.25, 0.82, 0.28, 0.76, 0.25, 0.79, 0.24, 0.72, 0.30, 0.78, 0.25, 0.70])
            ax.plot(xs, ys, color=RED, lw=1.6, zorder=4)
            ax.axhline(my0 + mh*0.55, xmin=(mx0+0.08)/12.2, xmax=(mx0+mw-0.08)/12.2, color=INK, ls=":", lw=1.0, zorder=4)
        elif i == 1:
            # Mini neural net nodes
            for ly in (0.25, 0.50, 0.75):
                ax.add_patch(Circle((mx0 + 0.45, my0 + mh*ly), 0.06, fc=ORANGE, ec=INK, lw=0.7, zorder=5))
                ax.add_patch(Circle((mx0 + 1.20, my0 + mh*ly), 0.06, fc=BLUE, ec=INK, lw=0.7, zorder=5))
                for ly2 in (0.25, 0.50, 0.75):
                    ax.plot([mx0 + 0.45, mx0 + 1.20], [my0 + mh*ly, my0 + mh*ly2], color=SLATE, lw=0.5, zorder=4)
            ax.add_patch(Circle((mx0 + 1.95, my0 + mh*0.50), 0.07, fc=ORANGE, ec=INK, lw=0.8, zorder=5))
            for ly in (0.25, 0.50, 0.75):
                ax.plot([mx0 + 1.20, mx0 + 1.95], [my0 + mh*ly, my0 + mh*0.50], color=SLATE, lw=0.6, zorder=4)
        elif i == 2:
            # Step counter 1-2-3 reset
            ax.step(xs[:10], my0 + mh * np.array([0.15, 0.40, 0.65, 0.88, 0.15, 0.40, 0.15, 0.40, 0.65, 0.88]),
                    color=ORANGE, lw=1.8, zorder=4)
            ax.text(mx0 + mw - 0.15, my0 + mh*0.5, "k=1,2,3\n(sama rata)", ha="right", va="center", fontsize=6.8, color=ORANGE_DARK, fontweight="bold")
        else:
            # Smooth CUSUM ramp hitting threshold
            ys = my0 + mh * np.array([0.10, 0.10, 0.10, 0.35, 0.62, 0.88, 0.10, 0.16, 0.22, 0.10, 0.16, 0.22, 0.28, 0.36, 0.44, 0.52, 0.62, 0.72])
            ax.plot(xs, ys, color=GREEN_DARK, lw=2.0, zorder=4)
            ax.plot([mx0 + 0.10, mx0 + mw - 0.10], [my0 + mh*0.76, my0 + mh*0.76], color=BLUE, ls="--", lw=1.2, zorder=4)

        ax.text(cx + 0.16, 3.04, mek, ha="left", va="center", fontsize=7.6, color=INK, linespacing=1.25)
        ax.text(cx + 0.16, 2.48, pros, ha="left", va="center", fontsize=7.5, fontweight="bold", color=col, linespacing=1.25)
        ax.text(cx + cw/2, 2.08, cit, ha="center", va="center", fontsize=6.6, style="italic", color=MUTED)

    # Bawah: Flowchart Alur Pemilihan Keputusan (4 gerbang logika -> CUSUM Dua Arah + Ambang Adaptif)
    box(ax, 0.16, 0.18, 11.88, 1.48, fc=BLUE_PALE, ec=BLUE, lw=1.5, r=0.14, zorder=2)
    ax.text(0.40, 1.42, "ALUR PEMILIHAN METODE (SUBBAB 1.2.6)", ha="left", va="center",
            fontsize=8.2, fontweight="bold", color=BLUE_DARK)

    gates = [
        (0.42, "Butuh memori\nlintas waktu?", "Tolak SAW/AHP"),
        (3.25, "Ringan tanpa\nlatihan data besar?", "Tolak ML/ANN"),
        (6.08, "Timbang bobot\nbukti LLR?", "Tolak k-berturut"),
        (8.92, "CUSUM Dua Arah\n+ Ambang Adaptif", "Kaitkan biaya & headroom"),
    ]
    for gi, (gx, gtxt, gsub) in enumerate(gates):
        gcol = GREEN if gi == 3 else BLUE
        gbg = GREEN_PALE if gi == 3 else BG_WHITE
        box(ax, gx, 0.34, 2.45, 0.88, fc=gbg, ec=gcol, lw=(1.8 if gi == 3 else 1.2), r=0.10, zorder=3)
        ax.text(gx + 1.225, 0.90, gtxt, ha="center", va="center", fontsize=7.8, fontweight="bold", color=INK, zorder=4)
        ax.text(gx + 1.225, 0.48, gsub, ha="center", va="center", fontsize=6.9, color=(GREEN_DARK if gi == 3 else RED_DARK), zorder=4)
        if gi < 3:
            arrow(ax, gx + 2.47, 0.78, gx + 2.81, 0.78, color=BLUE, lw=1.8, ms=11)

    plt.tight_layout(pad=0.12)
    fig.savefig(path, dpi=300, facecolor=BG_WHITE)
    plt.close(fig)
    return path


# ===========================================================================
# ASSET 06 (Slide 6): Histeresis Simetris vs Asimetris Tetap vs Adaptif
# ===========================================================================
def gen_06_tiga_histeresis():
    path = os.path.join(OUT_DIR, "fig06_tiga_histeresis.png")
    fig, axes = plt.subplots(3, 1, figsize=(12.2, 4.85), dpi=300, sharex=True)
    fig.patch.set_facecolor(BG_WHITE)

    t = np.arange(0, 60)
    # Profil gangguan ilustratif:
    # t=0..9 normal (headroom longgar), t=10..17 degradasi, t=18..19 pulih semu, t=20..24 kambuh,
    # t=25..37 normal, t=38..59 JAM SIBUK (headroom sempit) dengan degradasi singkat t=40..44 lalu normal t=45..59
    bad = np.zeros(len(t), dtype=int)
    bad[10:18] = 1
    bad[20:25] = 1
    bad[40:45] = 1

    # Helper visual status: 1=SEHAT (hijau), 0=DIEVAKUASI (merah/oranye)
    # 1) Histeresis Simetris (h_down = h_up rendah -> cepat pulih semu di t=18..19 -> osilasi!)
    st_sym = np.ones(len(t))
    st_sym[12:18] = 0
    st_sym[18:20] = 1   # TERTIPU pulih semu!
    st_sym[22:27] = 0
    st_sym[42:47] = 0

    # 2) Histeresis Asimetris Tetap (h_up = 4*h_down -> aman di t=18..19, TAPI di jam sibuk t=45..57 menahan kapasitas terlalu lama!)
    st_asym = np.ones(len(t))
    st_asym[12:34] = 0  # Aman dari pulih semu, pulih t=34
    st_asym[42:56] = 0  # Terlalu lama menahan kapasitas saat jam sibuk!

    # 3) Ambang Adaptif (saat longgar t<38: asimetri besar aman dari pulih semu; saat sibuk t>=38: asimetri mengecil -> pulih cepat t=49!)
    st_adap = np.ones(len(t))
    st_adap[12:34] = 0  # Longgar -> hati-hati, tidak tertipu pulih semu
    st_adap[43:49] = 0  # Sibuk -> sedikit lebih tahan evakuasi & pulih jauh lebih cepat!

    configs = [
        (axes[0], st_sym, "1. Histeresis Simetris (h↓ = h↑)", ORANGE,
         "Tertipu pulih semu → osilasi & menambatkan koneksi ke jalur buruk!", (19, 0.52, "Pulih semu!\n(Osilasi)", RED)),
        (axes[1], st_asym, "2. Histeresis Asimetris Tetap (h↑ = 4·h↓)", ORANGE,
         "Anti pulih semu saat longgar, tetapi menahan kapasitas terlalu lama saat jam sibuk!", (50.5, 0.52, "Kapasitas tertahan (U)\nterlalu lama saat sibuk!", ORANGE_DARK)),
        (axes[2], st_adap, "3. Ambang Adaptif Berbasis Headroom (Usulan)", BLUE,
         "Asimetri lebar saat headroom longgar; otomatis menyusut saat jam sibuk!", (49.5, 0.52, "Pulih lebih cepat\nsaat headroom sempit!", GREEN_DARK)),
    ]

    for idx, (ax, st, ttl, lcol, sub, ann) in enumerate(configs):
        ax.set_facecolor(BG_WHITE)
        # Latar fase
        ax.axvspan(10, 18, color=RED_PALE, alpha=0.85, zorder=0)
        ax.axvspan(18, 20, color=ORANGE_PALE, alpha=0.85, zorder=0)
        ax.axvspan(20, 25, color=RED_PALE, alpha=0.85, zorder=0)
        ax.axvspan(38, 60, color=BLUE_PALE, alpha=0.25, zorder=0)
        ax.axvspan(40, 45, color=RED_PALE, alpha=0.85, zorder=0)
        ax.axvline(38, color=BLUE, ls="--", lw=1.2, zorder=2)

        # Plot status step
        ax.step(t, st, where="post", color=lcol, lw=2.4, zorder=4)
        ax.fill_between(t, 0, st, step="post", color=GREEN_PALE, alpha=0.55, zorder=2)

        ax.set_ylim(-0.18, 1.32)
        ax.set_yticks([0, 1])
        ax.set_yticklabels(["EVAKUASI", "SEHAT"], fontsize=7.6, fontweight="bold", color=INK)
        ax.set_title(f"{ttl}   —   {sub}", loc="left", fontsize=8.8, fontweight="bold", color=INK, pad=4)
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)

        # Anotasi spesifik
        ax_x, ax_y, atxt, acol = ann
        ax.text(ax_x, ax_y, atxt, ha="center", va="center", fontsize=7.4, fontweight="bold", color=acol,
                bbox=dict(boxstyle="round,pad=0.25", fc=BG_WHITE, ec=acol, lw=1.1), zorder=6)

        if idx == 0:
            ax.text(14, 1.15, "Degradasi", ha="center", fontsize=7.2, fontweight="bold", color=RED_DARK)
            ax.text(19, 1.15, "Semu", ha="center", fontsize=7.0, fontweight="bold", color=ORANGE_DARK)
            ax.text(22.5, 1.15, "Kambuh", ha="center", fontsize=7.2, fontweight="bold", color=RED_DARK)
            ax.text(49, 1.15, "JAM SIBUK (Headroom Sempit)", ha="center", fontsize=7.4, fontweight="bold", color=BLUE_DARK)
            ax.text(59.2, 1.15, "ILUSTRASI", ha="right", fontsize=7.0, fontweight="bold", color=ORANGE_DARK,
                    bbox=dict(boxstyle="round,pad=0.18", fc=ORANGE_PALE, ec=ORANGE, lw=0.8))

    axes[2].set_xlabel("Waktu / Siklus Pengamatan (k)   [Merah: Degradasi Nyata · Oranye: Pulih Semu · Biru: Jam Sibuk]",
                       fontsize=8.4, fontweight="bold", color=SLATE)
    axes[2].set_xlim(0, 59)

    plt.tight_layout(pad=0.6)
    fig.savefig(path, dpi=300, facecolor=BG_WHITE)
    plt.close(fig)
    return path


# ===========================================================================
# ASSET 07 (Slide 7): State of the Art & Research Gap Visual Matrix
# ===========================================================================
def gen_07_sota_gap():
    path = os.path.join(OUT_DIR, "fig07_sota_gap.png")
    fig, (axL, axR) = plt.subplots(1, 2, figsize=(12.2, 4.95), dpi=300, gridspec_kw={"width_ratios": [1.38, 0.92]})
    fig.patch.set_facecolor(BG_WHITE)

    # --- PANEL KIRI: MATRIKS CEKLIS STATE OF THE ART ---
    axL.set_facecolor(BG_WHITE)
    axL.set_xlim(0, 10)
    axL.set_ylim(0, 9.2)
    axL.axis("off")

    cols_hdr = ["Klaster Penelitian (Tabel 10)", "Deteksi\nSekuensial", "Histeresis\nAsimetris", "Komitmen NAT\n& Headroom", "Sadar\nSRLG", "Minimal\nRemap"]
    cx_pos = [0.1, 4.2, 5.35, 6.50, 7.65, 8.80]
    cw_list = [4.05, 1.10, 1.10, 1.10, 1.10, 1.10]

    # Header
    box(axL, 0.1, 8.15, 9.8, 0.92, fc=BLUE, ec=BLUE, lw=1.0, r=0.10, zorder=2)
    for htxt, cx, cw in zip(cols_hdr, cx_pos, cw_list):
        axL.text(cx + cw/2 if cx > 0.2 else cx + 0.15, 8.61, htxt,
                 ha=("center" if cx > 0.2 else "left"), va="center",
                 fontsize=7.6, fontweight="bold", color=BG_WHITE, zorder=3)

    # Data matriks (1=Penuh hijau, 0.5=Parsial/Heuristik oranye, 0=Tidak ada merah/abu)
    rows = [
        ("Page (1954); Lorden (1971); Xie (2021)\nTeori CUSUM & Quickest Change Detection",        [1, 0, 0, 0, 0]),
        ("Wang (2002); Tartakovsky (2006)\nCUSUM Deteksi Anomali & Intrusi Jaringan",               [1, 0, 0, 0, 0]),
        ("Juan (2022); Alhabo (2018); Tournaire (2023)\nHandover LEO & Ambang Ganda Cloud",         [0, 1, 0.5, 0, 0]),
        ("Cao (2000); Amalia (2022); Arfianita (2024)\nLoad Balancing Hash & PCC MikroTik Statis",  [0, 0, 0, 0, 0.5]),
        ("Akella (2008); Natarajan (2009)\nMultihoming Dinamis & SCTP Potentially-Failed",          [0.5, 0.5, 0, 0, 0]),
        ("Troia (2025); Ali et al. (2025)\nSD-WAN Probe SLA & Agregasi Multi-ISP ANN",              [0.5, 0.5, 0, 0, 0]),
        ("Ma (2023); Garcia (2025); Hammer (2024)\nKarakterisasi Degradasi & Siklus 15s Starlink",  [0, 0, 0, 0.5, 0]),
        ("PENELITIAN INI (USULAN TESIS)\nCUSUM + Ambang Adaptif + SRLG + PCC Minimal",              [1, 1, 1, 1, 1]),
    ]

    rh = 0.92
    for r_i, (rname, flags) in enumerate(rows):
        ry = 7.12 - r_i * 0.98
        is_us = (r_i == len(rows) - 1)
        bg = GREEN_PALE if is_us else (BG_WHITE if r_i % 2 == 0 else BG_SOFT)
        ec = GREEN if is_us else LINE_SOFT
        box(axL, 0.1, ry, 9.8, rh, fc=bg, ec=ec, lw=(1.8 if is_us else 0.8), r=0.08, zorder=2)
        axL.text(0.24, ry + rh/2, rname, ha="left", va="center",
                 fontsize=7.35, fontweight=("bold" if is_us else "normal"),
                 color=(GREEN_DARK if is_us else INK), zorder=3)
        for j, fl in enumerate(flags):
            fx = cx_pos[j + 1] + cw_list[j + 1] / 2
            fy = ry + rh / 2
            if fl == 1:
                axL.add_patch(Circle((fx, fy), 0.24, fc=GREEN, ec="none", zorder=4))
                # Vector checkmark (zero font dependency!)
                axL.plot([fx - 0.11, fx - 0.02, fx + 0.13], [fy - 0.01, fy - 0.10, fy + 0.11],
                         color=BG_WHITE, lw=2.0, solid_capstyle="round", solid_joinstyle="round", zorder=5)
            elif fl == 0.5:
                axL.add_patch(Circle((fx, fy), 0.24, fc=ORANGE_PALE, ec=ORANGE, lw=1.3, zorder=4))
                axL.add_patch(Wedge((fx, fy), 0.23, 90, 270, fc=ORANGE, ec="none", zorder=5))
            else:
                axL.add_patch(Circle((fx, fy), 0.20, fc=RED_PALE, ec="none", zorder=4))
                axL.plot([fx - 0.09, fx + 0.09], [fy, fy], color=RED, lw=1.8, solid_capstyle="round", zorder=5)

    # Legenda vektor kecil bawah kiri (tanpa karakter yang tidak ada di Segoe UI)
    axL.add_patch(Circle((0.30, 0.14), 0.14, fc=GREEN, ec="none", zorder=4))
    axL.plot([0.23, 0.29, 0.38], [0.14, 0.08, 0.21], color=BG_WHITE, lw=1.5, zorder=5)
    axL.text(0.55, 0.14, "Tercakup penuh", va="center", fontsize=7.4, fontweight="bold", color=SLATE)

    axL.add_patch(Circle((2.75, 0.14), 0.14, fc=ORANGE_PALE, ec=ORANGE, lw=1.1, zorder=4))
    axL.add_patch(Wedge((2.75, 0.14), 0.13, 90, 270, fc=ORANGE, ec="none", zorder=5))
    axL.text(3.00, 0.14, "Parsial / heuristik", va="center", fontsize=7.4, fontweight="bold", color=SLATE)

    axL.add_patch(Circle((5.45, 0.14), 0.13, fc=RED_PALE, ec="none", zorder=4))
    axL.plot([5.39, 5.51], [0.14, 0.14], color=RED, lw=1.5, zorder=5)
    axL.text(5.70, 0.14, "Belum dibahas", va="center", fontsize=7.4, fontweight="bold", color=SLATE)

    # --- PANEL KANAN: PETA KUADRAN RESEARCH GAP ---
    axR.set_facecolor(BG_WHITE)
    axR.set_xlim(0, 10)
    axR.set_ylim(0, 10)
    axR.spines["top"].set_visible(False)
    axR.spines["right"].set_visible(False)
    axR.spines["left"].set_color(SLATE)
    axR.spines["bottom"].set_color(SLATE)

    # Kuadran kanan atas = Research Gap
    axR.axvspan(5.2, 10, ymin=0.52, ymax=1.0, color=GREEN_PALE, alpha=0.65, zorder=0)
    axR.axvline(5.2, color=LINE_SOFT, ls="--", lw=1.1)
    axR.axhline(5.2, color=LINE_SOFT, ls="--", lw=1.1)
    axR.text(7.6, 9.45, "ZONA RESEARCH GAP", ha="center", va="center",
             fontsize=8.0, fontweight="bold", color=GREEN_DARK)

    pts = [
        (1.6, 1.5, "PCC Statis\n(Amalia; Arfianita)", RED, 0.90),
        (2.4, 4.3, "SD-WAN / Failover\n(Troia; Akella)", ORANGE, -0.95),
        (3.4, 7.2, "Handover LEO /\nCloud (Juan; Tournaire)", ORANGE, 1.05),
        (7.4, 2.4, "CUSUM Klasik &\nAnomali (Lorden; Wang)", BLUE, 1.00),
        (7.7, 7.6, "USULAN TESIS\nAmbang Adaptif\nSRLG + PCC", GREEN, -1.42),
    ]
    for px, py, plbl, pcol, dy in pts:
        sz = 260 if pcol == GREEN else 110
        axR.scatter([px], [py], s=sz, color=pcol, edgecolors=INK if pcol == GREEN else BG_WHITE, lw=1.5, zorder=5)
        axR.text(px, py + dy, plbl, ha="center", va="center",
                 fontsize=(8.0 if pcol == GREEN else 7.2),
                 fontweight=("bold" if pcol == GREEN else "normal"),
                 color=(GREEN_DARK if pcol == GREEN else INK), zorder=6)

    axR.set_xticks([2.5, 7.6])
    axR.set_xticklabels(["Heuristik / Statis", "Deteksi Sekuensial\n(CUSUM / LLR)"], fontsize=7.6, fontweight="bold", color=INK)
    axR.set_yticks([2.5, 7.6])
    axR.set_yticklabels(["Tanpa Komitmen\n& Headroom", "Komitmen NAT +\nHeadroom + SRLG"], fontsize=7.6, fontweight="bold", color=INK)
    axR.set_xlabel("Kematangan Deteksi Perubahan", fontsize=8.4, fontweight="bold", color=BLUE_DARK, labelpad=6)
    axR.set_ylabel("Kesadaran Komitmen Per-Koneksi & SRLG", fontsize=8.4, fontweight="bold", color=BLUE_DARK, labelpad=4)
    axR.set_title("Peta Posisi & Kesenjangan Riset", fontsize=9.4, fontweight="bold", color=INK, pad=8)

    plt.tight_layout(pad=0.6)
    fig.savefig(path, dpi=300, facecolor=BG_WHITE)
    plt.close(fig)
    return path


# ===========================================================================
# ASSET 08 (Slide 8): Hubungan Masalah → Metode → Hasil & 4 Indikator (E,U,F,QoS)
# ===========================================================================
def gen_08_kerangka_indikator():
    path = os.path.join(OUT_DIR, "fig08_kerangka_indikator.png")
    fig, ax = plt.subplots(figsize=(12.2, 4.15), dpi=300)
    fig.patch.set_facecolor(BG_WHITE)
    ax.set_facecolor(BG_WHITE)
    ax.set_xlim(0, 12.2)
    ax.set_ylim(0, 4.35)
    ax.axis("off")

    # BARIS ATAS: Alur Kausal Masalah -> Metode -> Hasil
    boxes_top = [
        (0.12, 2.55, 3.50, 1.65, RED_PALE, RED, "PERMASALAHAN (1.3)",
         "• FO & 2 Starlink (SRLG) fluktuatif\n• PCC statis buta packet loss & RTT\n• Komitmen NAT menjebak koneksi\n• Ambang tetap memicu osilasi / boros U"),
        (4.30, 2.55, 3.60, 1.65, BLUE_PALE, BLUE, "METODE USULAN (1.5)",
         "1. CUSUM 2 arah (loss & RTT)\n2. Ambang adaptif (NAT + headroom)\n3. Peta aksi SRLG + minimal-remap\n4. Aktuator PCC & pembanding nftables"),
        (8.58, 2.55, 3.50, 1.65, GREEN_PALE, GREEN, "HASIL DIHARAPKAN (H1 & H2)",
         "• H1: E & F turun pada U setara\n  (vs k-sampel & CUSUM simetris)\n• H2: E turun & QoS klien membaik\n  (vs PCC statis 1:1:1 saat degradasi)"),
    ]
    for bx, by, bw, bh, bg, ec, ttl, txt in boxes_top:
        box(ax, bx, by, bw, bh, fc=bg, ec=ec, lw=1.6, r=0.14, zorder=2)
        box(ax, bx, by + bh - 0.38, bw, 0.38, fc=ec, ec=ec, lw=1.0, r=0.12, zorder=3)
        ax.text(bx + bw/2, by + bh - 0.19, ttl, ha="center", va="center", fontsize=8.3, fontweight="bold", color=BG_WHITE, zorder=4)
        ax.text(bx + 0.16, by + 0.62, txt, ha="left", va="center", fontsize=7.6, color=INK, linespacing=1.32, zorder=4)

    arrow(ax, 3.66, 3.38, 4.26, 3.38, color=BLUE, lw=2.4, ms=15)
    arrow(ax, 7.94, 3.38, 8.54, 3.38, color=GREEN, lw=2.4, ms=15)

    # BARIS BAWAH: 4 Kartu Indikator Evaluasi (E, U, F, QoS) dengan mini-ikon grafis
    ax.text(0.14, 2.18, "EMPAT INDIKATOR EVALUASI KUANTITATIF (TABEL 7 & TABEL 9)", ha="left", va="center",
            fontsize=8.2, fontweight="bold", color=BLUE_DARK)

    inds = [
        ("E", "Paparan (Exposure)", "Target: SERENDAH MUNGKIN (↓)", "Porsi koneksi baru yang dikirim ke jalur terdegradasi", RED, RED_PALE),
        ("U", "Kapasitas Tertahan", "Target: SETARA / TERKENDALI", "Porsi kapasitas jalur sehat yang menganggur (ditahan)", ORANGE, ORANGE_PALE),
        ("F", "Frekuensi Rekonfigurasi", "Target: SERENDAH MUNGKIN (↓)", "Jumlah perubahan status / remap bucket per jam", BLUE, BLUE_PALE),
        ("QoS", "Kualitas Sisi Klien", "Target: MEMBAIK (↓/↑)", "Delay↓, Jitter↓, Packet Loss↓, & Throughput↑", GREEN, GREEN_PALE),
    ]
    iw = 2.82
    ig = 0.22
    for i, (sym, nm, tgt, desc, col, pale) in enumerate(inds):
        ix = 0.12 + i * (iw + ig)
        box(ax, ix, 0.12, iw, 1.88, fc=BG_WHITE, ec=col, lw=1.4, r=0.14, zorder=2)
        # Badge simbol kiri atas
        box(ax, ix + 0.14, 1.36, 0.62, 0.48, fc=col, ec=col, r=0.10, zorder=3)
        ax.text(ix + 0.45, 1.60, sym, ha="center", va="center", fontsize=11.0, fontweight="bold", color=BG_WHITE, zorder=4)
        ax.text(ix + 0.86, 1.70, nm, ha="left", va="center", fontsize=8.4, fontweight="bold", color=INK, zorder=4)
        ax.text(ix + 0.86, 1.44, tgt, ha="left", va="center", fontsize=6.9, fontweight="bold", color=col, zorder=4)

        # Mini-bar visual di dalam kartu
        box(ax, ix + 0.14, 0.72, iw - 0.28, 0.50, fc=pale, ec="none", r=0.08, zorder=3)
        if i == 0:  # E turun
            ax.barh([1.05, 0.86], [1.9, 0.45], left=ix + 0.25, height=0.12, color=[RED, GREEN], zorder=4)
            ax.text(ix + 2.22, 1.05, "Statis", va="center", fontsize=6.4, color=RED_DARK)
            ax.text(ix + 0.78, 0.86, "Usulan ↓", va="center", fontsize=6.5, fontweight="bold", color=GREEN_DARK)
        elif i == 1:  # U seimbang
            xs = np.linspace(ix + 0.28, ix + iw - 0.28, 20)
            ys = 0.78 + 0.36 * np.exp(-1.5 * (xs - (ix + 0.28)))
            ax.plot(xs, ys, color=ORANGE_DARK, lw=1.8, zorder=4)
            ax.scatter([ix + 1.05], [0.89], color=BLUE, s=36, zorder=5)
            ax.text(ix + 1.18, 1.00, "Titik lutut E–U", fontsize=6.6, fontweight="bold", color=BLUE_DARK)
        elif i == 2:  # F meredam osilasi
            xs = np.linspace(ix + 0.28, ix + iw - 0.28, 16)
            ax.plot(xs, 1.08 + 0.08 * np.sin(np.arange(16)*2.5), color=ORANGE, lw=1.2, zorder=4)
            ax.plot(xs, np.full_like(xs, 0.85), color=BLUE, lw=2.0, zorder=4)
            ax.text(ix + 1.45, 0.88, "Stabil (F ↓)", fontsize=6.5, fontweight="bold", color=BLUE_DARK)
        else:  # QoS 4 parameter
            for k, (ql, qc) in enumerate([("Delay↓", GREEN), ("Jitter↓", GREEN), ("Loss↓", GREEN), ("Tput↑", BLUE)]):
                ax.text(ix + 0.22 + k * 0.62, 0.97, ql, ha="left", va="center", fontsize=6.6, fontweight="bold", color=qc, zorder=4)

        ax.text(ix + 0.14, 0.40, desc, ha="left", va="center", fontsize=7.1, color=SLATE, wrap=True, zorder=4)

    plt.tight_layout(pad=0.10)
    fig.savefig(path, dpi=300, facecolor=BG_WHITE)
    plt.close(fig)
    return path


# ===========================================================================
# ASSET 09 (Slide 9): Kebaruan + Arsitektur Sistem Keseluruhan
# ===========================================================================
def gen_09_novelty_arsitektur():
    path = os.path.join(OUT_DIR, "fig09_novelty_arsitektur.png")
    fig, ax = plt.subplots(figsize=(12.2, 5.05), dpi=300)
    fig.patch.set_facecolor(BG_WHITE)
    ax.set_facecolor(BG_WHITE)
    ax.set_xlim(0, 12.2)
    ax.set_ylim(0, 5.3)
    ax.axis("off")

    # BAGIAN ATAS: Strip Perbandingan Terdahulu vs Kebaruan (height 1.15)
    box(ax, 0.12, 4.10, 5.65, 1.08, fc=ORANGE_PALE, ec=ORANGE, lw=1.3, r=0.12, zorder=2)
    ax.text(0.32, 4.94, "PENELITIAN TERDAHULU (BATAS SAAT INI)", fontsize=8.0, fontweight="bold", color=ORANGE_DARK)
    ax.text(0.32, 4.46, "• Rasio PCC statis (1:1:1) atau failover ambang heuristik tetap.\n• Belum mengaitkan ambang deteksi dengan komitmen NAT, headroom, & SRLG.",
            fontsize=7.5, color=INK, va="center", linespacing=1.30)

    arrow(ax, 5.82, 4.64, 6.38, 4.64, color=BLUE, lw=2.4, ms=14)

    box(ax, 6.42, 4.10, 5.66, 1.08, fc=GREEN_PALE, ec=GREEN, lw=1.6, r=0.12, zorder=2)
    ax.text(6.62, 4.94, "KEBARUAN YANG DIUSULKAN (3 TITIK SAMBUNG)", fontsize=8.0, fontweight="bold", color=GREEN_DARK)
    ax.text(6.62, 4.46, "• Menurunkan ambang (h↓*, h↑*) secara analitis dari komitmen per-koneksi + headroom.\n• Menggabungkan CUSUM 2 arah → Peta Aksi sadar-SRLG → Kuantisasi minimal-remap.",
            fontsize=7.5, color=INK, va="center", linespacing=1.30)

    # BAGIAN BAWAH: Diagram Arsitektur Sistem Menyeluruh (y=0.10 .. 3.92)
    box(ax, 0.12, 0.10, 11.96, 3.82, fc=BG_SOFT, ec=LINE_SOFT, lw=1.2, r=0.18, zorder=1)
    ax.text(0.32, 3.68, "ARSITEKTUR SISTEM KESELURUHAN (DATA PLANE ROUTER vs KONTROLER EKSTERNAL)",
            fontsize=8.3, fontweight="bold", color=BLUE_DARK)

    # Kolom 1: 3 Jalur WAN (x=0.3..2.35) — dinaikkan sedikit agar ether2-ISP-B tidak terpotong
    icon_fiber(ax, 1.28, 3.05, scale=0.84, color=GREEN, label="WAN1 · FO", sub="ether3-ISP-C")
    icon_starlink(ax, 1.28, 1.98, scale=0.82, color=RED, label="WAN2 · SL-A", sub="ether1-ISP-A")
    icon_starlink(ax, 1.28, 0.90, scale=0.82, color=ORANGE, label="WAN3 · SL-B", sub="ether2-ISP-B")
    box(ax, 0.42, 0.25, 1.78, 2.15, fc="none", ec=ORANGE, lw=1.2, ls="--", r=0.12, zorder=2)
    ax.text(2.15, 1.32, "SRLG", rotation=90, ha="right", va="center", fontsize=6.9, fontweight="bold", color=ORANGE_DARK)

    # Kolom 2: Router MikroTik RB1100AHx4 (Aktuator PCC) + Pelanggan
    box(ax, 2.85, 1.38, 2.45, 2.08, fc=BG_WHITE, ec=INK, lw=1.5, r=0.14, zorder=2)
    ax.text(4.07, 3.24, "DATA PLANE (AKTUATOR)", ha="center", va="center", fontsize=7.3, fontweight="bold", color=INK)
    icon_mikrotik(ax, 4.07, 2.52, scale=1.12, color=BLUE, label="MikroTik RB1100AHx4", sub="PCC Mangle + NAT + /ping")

    icon_clients(ax, 4.07, 0.68, scale=0.92, color=GREEN, label="Switch & Pelanggan", sub="LAN + Klien Uji QoS")
    arrow(ax, 4.07, 1.36, 4.07, 1.00, color=GREEN, lw=2.0)

    # Panah WAN -> MikroTik
    arrow(ax, 2.15, 2.90, 2.83, 2.70, color=GREEN, lw=2.0)
    arrow(ax, 2.15, 1.85, 2.83, 2.45, color=RED, lw=1.8, ls="--")
    arrow(ax, 2.15, 0.82, 2.83, 2.20, color=ORANGE, lw=1.8)

    # Kanal API-SSL (Biru)
    box(ax, 5.48, 2.05, 1.22, 0.80, fc=BLUE, ec=BLUE_DARK, lw=1.2, r=0.12, zorder=4)
    ax.text(6.09, 2.56, "API-SSL", ha="center", va="center", fontsize=8.0, fontweight="bold", color=BG_WHITE, zorder=5)
    ax.text(6.09, 2.24, "Port Mgmt", ha="center", va="center", fontsize=6.7, color=BLUE_PALE, zorder=5)
    arrow(ax, 5.32, 2.62, 5.48, 2.62, color=BLUE, lw=1.8, ms=10)
    arrow(ax, 6.72, 2.62, 7.05, 2.62, color=BLUE, lw=1.8, ms=10)
    arrow(ax, 7.05, 2.25, 6.72, 2.25, color=BLUE, lw=1.8, ms=10)
    arrow(ax, 5.48, 2.25, 5.32, 2.25, color=BLUE, lw=1.8, ms=10)
    ax.text(6.09, 3.04, "Baca: /ping,\nStok K, Trafik B", ha="center", va="center", fontsize=6.8, fontweight="bold", color=BLUE_DARK)
    ax.text(6.09, 1.72, "Tulis: Remap\nBucket PCC", ha="center", va="center", fontsize=6.8, fontweight="bold", color=GREEN_DARK)

    # Kolom 3: SERVER CONTROLLER EKSTERNAL (Biru)
    box(ax, 7.08, 0.25, 4.82, 3.22, fc=BLUE_PALE, ec=BLUE, lw=1.7, r=0.16, zorder=2)
    ax.text(9.49, 3.28, "SERVER CONTROLLER EKSTERNAL (Ubuntu + Python 3.11)", ha="center", va="center",
            fontsize=7.6, fontweight="bold", color=BLUE_DARK)

    # Modul di dalam Kontroler
    # 1. Monitoring Probe
    box(ax, 7.26, 2.34, 2.10, 0.72, fc=BG_WHITE, ec=BLUE, lw=1.2, r=0.10, zorder=3)
    ax.text(8.31, 2.82, "1. Monitoring /ping", ha="center", va="center", fontsize=7.6, fontweight="bold", color=BLUE_DARK)
    ax.text(8.31, 2.52, "1.1.1.1 & 8.8.8.8 (6 s)", ha="center", va="center", fontsize=6.8, color=SLATE)

    # 2. Basis Data JSONL (dinaikkan agar tidak menyentuh kotak hijau di bawahnya)
    icon_database(ax, 10.65, 2.86, scale=0.80, color=BLUE, label="Basis Data Log", sub="probe · CUSUM · NAT")
    arrow(ax, 9.38, 2.75, 10.12, 2.75, color=BLUE, lw=1.5, ms=10)

    # 3. Mesin Keputusan (CUSUM + Ambang Adaptif)
    box(ax, 7.26, 1.18, 2.30, 0.86, fc=BG_WHITE, ec=BLUE, lw=1.4, r=0.10, zorder=3)
    ax.text(8.41, 1.82, "2. CUSUM 2 Arah +", ha="center", va="center", fontsize=7.6, fontweight="bold", color=BLUE_DARK)
    ax.text(8.41, 1.56, "Ambang Adaptif", ha="center", va="center", fontsize=7.6, fontweight="bold", color=BLUE_DARK)
    ax.text(8.41, 1.32, "Loop cepat + Loop lambat", ha="center", va="center", fontsize=6.7, color=SLATE)
    arrow(ax, 8.31, 2.32, 8.31, 2.06, color=BLUE, lw=1.5, ms=10)

    # 4. Peta Aksi SRLG & Kuantisasi
    box(ax, 9.78, 1.18, 1.94, 0.86, fc=GREEN_PALE, ec=GREEN, lw=1.4, r=0.10, zorder=3)
    ax.text(10.75, 1.78, "3. Peta Aksi SRLG", ha="center", va="center", fontsize=7.5, fontweight="bold", color=GREEN_DARK)
    ax.text(10.75, 1.46, "& Minimal Remap\n(Pers. 10)", ha="center", va="center", fontsize=6.8, color=INK)
    arrow(ax, 9.58, 1.61, 9.76, 1.61, color=GREEN, lw=1.6, ms=10)

    # 5. Strip pembanding & uji terkendali
    box(ax, 7.26, 0.36, 4.46, 0.64, fc=BG_WHITE, ec=SLATE, lw=1.1, ls="--", r=0.10, zorder=3)
    ax.text(9.49, 0.68, "Segmen Uji & Pembanding:\ntc/netem (injeksi gangguan) + Linux nftables (jhash mode bayangan)",
            ha="center", va="center", fontsize=6.7, fontweight="bold", color=SLATE, linespacing=1.25)

    plt.tight_layout(pad=0.10)
    fig.savefig(path, dpi=300, facecolor=BG_WHITE)
    plt.close(fig)
    return path


# ===========================================================================
# ASSET 10 (Slide 10): Aliran Data (Loss & RTT -> PCC) + Mekanisme CUSUM 2 Arah
# ===========================================================================
def gen_10_aliran_cusum():
    path = os.path.join(OUT_DIR, "fig10_aliran_cusum.png")
    fig = plt.figure(figsize=(12.2, 4.95), dpi=300)
    fig.patch.set_facecolor(BG_WHITE)
    gs = fig.add_gridspec(2, 2, height_ratios=[0.78, 1.45], width_ratios=[1.35, 0.90], hspace=0.28, wspace=0.22)

    # --- ATAS (span 2 kolom): Flowchart Aliran Data End-to-End ---
    axTop = fig.add_subplot(gs[0, :])
    axTop.set_facecolor(BG_WHITE)
    axTop.set_xlim(0, 12.2)
    axTop.set_ylim(0, 1.75)
    axTop.axis("off")

    flow = [
        ("1. Probe /ping", "2 target / WAN\ntiap Δt = 6 s", BLUE, BLUE_PALE),
        ("2. Binerisasi (1)", "Loss atau RTT >\nmed_900s + 30ms", ORANGE, ORANGE_PALE),
        ("3. Pola y_k", "{00, 10, 01, 11}\n1 target diabaikan", ORANGE, ORANGE_PALE),
        ("4. Skor LLR (2–3)", "11 → +3,63 nat\nlain → −0,288 nat", BLUE, BLUE_PALE),
        ("5. CUSUM (4)", "Akumulasi S↓ & S↑\n(lantai 0)", BLUE, BLUE_PALE),
        ("6. Aksi PCC (10)", "S↓≥h↓ / S↑≥h↑\n→ Remap minimal", GREEN, GREEN_PALE),
    ]
    fw, fg = 1.82, 0.23
    for i, (ft, fs, fc, fbg) in enumerate(flow):
        fx = 0.08 + i * (fw + fg)
        box(axTop, fx, 0.16, fw, 1.38, fc=fbg, ec=fc, lw=1.4, r=0.14, zorder=2)
        box(axTop, fx, 1.12, fw, 0.42, fc=fc, ec=fc, r=0.12, zorder=3)
        axTop.text(fx + fw/2, 1.33, ft, ha="center", va="center", fontsize=7.6, fontweight="bold", color=BG_WHITE, zorder=4)
        axTop.text(fx + fw/2, 0.62, fs, ha="center", va="center", fontsize=7.3, color=INK, linespacing=1.28, zorder=4)
        if i < len(flow) - 1:
            arrow(axTop, fx + fw + 0.02, 0.85, fx + fw + fg - 0.02, 0.85, color=BLUE, lw=1.8, ms=11)

    # --- BAWAH KIRI: Grafik Mekanisme CUSUM Dua Arah (Degradasi & Pemulihan) ---
    axC = fig.add_subplot(gs[1, 0])
    axC.set_facecolor(BG_WHITE)
    # Simulasi Starlink A (l(11)=+3.633, l(oth)=-0.288, h_down=6.0, h_up=10.8)
    pats = ["00", "10", "00", "11", "11", "11", "00", "00", "11", "00", "00", "00", "00"]
    l11, l0 = 3.633, -0.288
    sd_vals, su_vals = [], []
    sd, su, st = 0.0, 0.0, "SEHAT"
    for p in pats:
        ll = l11 if p == "11" else l0
        sd = max(0.0, sd + ll)
        su = max(0.0, su - ll)
        sd_vals.append(sd)
        su_vals.append(su)
        if st == "SEHAT" and sd >= 6.0:
            st = "EVAK"
            sd, su = 0.0, 0.0
    ks = np.arange(1, len(pats) + 1)
    axC.axvspan(3.6, 6.4, color=RED_PALE, alpha=0.85, zorder=0)
    axC.axvspan(6.6, 8.4, color=ORANGE_PALE, alpha=0.80, zorder=0)
    axC.axvspan(8.6, 9.4, color=RED_PALE, alpha=0.85, zorder=0)

    axC.plot(ks, sd_vals, "-o", color=RED, lw=2.2, ms=5.5, label=r"$S_k^{\downarrow}$ (Bukti Degradasi)")
    axC.plot(ks, su_vals, "-s", color=GREEN, lw=2.2, ms=5.0, label=r"$S_k^{\uparrow}$ (Bukti Pemulihan)")
    axC.axhline(6.0, color=RED, ls="--", lw=1.3, label=r"Ambang Evakuasi $h^{\downarrow*}$")
    axC.annotate("k=2: '10' diabaikan\n(bukan jalur rusak)", xy=(2, 0.1), xytext=(1.05, 3.0),
                 arrowprops=dict(arrowstyle="->", color=SLATE, lw=1.0), fontsize=7.2, fontweight="bold", color=SLATE)
    axC.annotate("Evakuasi! (S↓ ≥ h↓*)\nLalu reset S↓, S↑ → 0", xy=(5, 7.27), xytext=(5.6, 7.8),
                 arrowprops=dict(arrowstyle="->", color=RED, lw=1.2), fontsize=7.5, fontweight="bold", color=RED_DARK)
    axC.annotate("k=9: 1× '11' menjatuhkan\nS↑ kembali ke 0 (anti pulih semu)", xy=(9, 0.05), xytext=(8.6, 3.6),
                 arrowprops=dict(arrowstyle="->", color=ORANGE_DARK, lw=1.2), fontsize=7.2, fontweight="bold", color=ORANGE_DARK)

    axC.set_xticks(ks)
    axC.set_xticklabels([f"k={k}\n{p}" for k, p in zip(ks, pats)], fontsize=7.2, color=INK)
    axC.set_ylim(-0.5, 9.6)
    axC.set_ylabel("Nilai Statistik CUSUM (nat)", fontsize=8.3, fontweight="bold", color=INK)
    axC.set_title("Mekanisme CUSUM Dua Arah: Cepat Evakuasi, Hati-Hati Pulih  [ILUSTRASI]", fontsize=8.8, fontweight="bold", color=INK, pad=6)
    axC.legend(frameon=True, facecolor=BG_WHITE, edgecolor=LINE_SOFT, fontsize=7.1, loc="upper left")
    axC.spines["top"].set_visible(False)
    axC.spines["right"].set_visible(False)
    axC.grid(True, ls="--", alpha=0.35, color=LINE_SOFT)

    # --- BAWAH KANAN: Grafik Data Aktual Kalibrasi Tabel 6 (3 WAN) ---
    axB = fig.add_subplot(gs[1, 1])
    axB.set_facecolor(BG_WHITE)
    links = ["Starlink A", "Starlink B", "Fiber Optic"]
    t_ev = [101, 98, 38]
    t_pu = [276, 273, 251]
    x = np.arange(len(links))
    w = 0.35
    axB.bar(x - w/2, t_ev, w, color=RED, label="Tunda Evakuasi (s)", zorder=3)
    axB.bar(x + w/2, t_pu, w, color=GREEN, label="Tunda Pemulihan (s)", zorder=3)
    for i in range(3):
        axB.text(i - w/2, t_ev[i] + 6, f"{t_ev[i]}s", ha="center", va="bottom", fontsize=7.6, fontweight="bold", color=RED_DARK)
        axB.text(i + w/2, t_pu[i] + 6, f"{t_pu[i]}s", ha="center", va="bottom", fontsize=7.6, fontweight="bold", color=GREEN_DARK)
    axB.set_xticks(x)
    axB.set_xticklabels(links, fontsize=8.0, fontweight="bold", color=INK)
    axB.set_ylim(0, 335)
    axB.set_ylabel("Tunda Orde-Pertama (detik)", fontsize=8.2, fontweight="bold", color=INK)
    axB.set_title("Asimetri Informasi Bawaan (Tabel 6)\nData Empiris 19 Sesi (h = 12, Δt = 6 s)", fontsize=8.8, fontweight="bold", color=INK, pad=6)
    axB.legend(frameon=False, fontsize=7.3, loc="upper right")
    axB.spines["top"].set_visible(False)
    axB.spines["right"].set_visible(False)
    axB.grid(axis="y", ls="--", alpha=0.35, color=LINE_SOFT, zorder=0)

    plt.subplots_adjust(left=0.055, right=0.985, top=0.96, bottom=0.11)
    fig.savefig(path, dpi=300, facecolor=BG_WHITE)
    plt.close(fig)
    return path


# ===========================================================================
# ASSET 11 (Slide 11): Ambang Adaptif (Headroom) + Diagram Loop Cepat & Lambat
# ===========================================================================
def gen_11_ambang_dualoop():
    path = os.path.join(OUT_DIR, "fig11_ambang_dualoop.png")
    fig, (axL, axR) = plt.subplots(1, 2, figsize=(12.2, 4.95), dpi=300, gridspec_kw={"width_ratios": [1.08, 1.02]})
    fig.patch.set_facecolor(BG_WHITE)

    # --- PANEL KIRI: Kurva Ambang Adaptif Pers. (7)-(9) terhadap Headroom H(t) ---
    q0_11, p1, dt = 0.00674, 0.25, 6.0
    l11, l0 = math.log(1 - p1 + p1 / q0_11), math.log(1 - p1)
    q1_11 = p1 + (1 - p1) * q0_11
    Dd = q1_11 * l11 + (1 - q1_11) * l0
    Du = q0_11 * (-l11) + (1 - q0_11) * (-l0)
    ci, wi, lam, Emin, nu, tfp, tev, b0, eps = 100.0, 1/3, 15.0, 40.0, 1/3600.0, 180.0, 60.0, 0.05, 0.05

    Hs = np.linspace(0.03, 0.85, 180)
    hds, hus = [], []
    for hv in Hs:
        bH = b0 / (hv + eps)
        hd = math.log((bH * ci * tfp * Dd) / (nu * dt * dt * lam * wi * Emin))
        hu = math.log((lam * wi * tev * Emin * Du) / (nu * dt * dt * bH * ci))
        hds.append(hd)
        hus.append(hu)

    axL.set_facecolor(BG_WHITE)
    axL.plot(Hs * 100, hus, color=GREEN, lw=2.6, label=r"Ambang Pemulihan $h^{\uparrow*}$ (Pers. 9)")
    axL.plot(Hs * 100, hds, color=RED, lw=2.6, label=r"Ambang Evakuasi $h^{\downarrow*}$ (Pers. 8)")
    axL.fill_between(Hs * 100, hds, hus, color=ORANGE_PALE, alpha=0.55, label="Zona Penyangga Asimetris")

    # Sorot 2 kondisi: H=10% (Sibuk) dan H=75% (Normal)
    idx_b = np.argmin(np.abs(Hs - 0.10))
    idx_a = np.argmin(np.abs(Hs - 0.75))
    axL.axvline(10, color=ORANGE, ls=":", lw=1.4)
    axL.axvline(75, color=BLUE, ls=":", lw=1.4)
    axL.scatter([10, 10, 75, 75], [hds[idx_b], hus[idx_b], hds[idx_a], hus[idx_a]],
                color=[RED, GREEN, RED, GREEN], s=48, zorder=5, edgecolors=BG_WHITE, lw=1.0)

    axL.annotate(f"Jam Sibuk (H=10%)\nh↑/h↓ = {hus[idx_b]/hds[idx_b]:.2f}×\n(Asimetri menyusut!)",
                 xy=(10, hus[idx_b]), xytext=(16, 10.65),
                 arrowprops=dict(arrowstyle="->", color=ORANGE_DARK, lw=1.2),
                 fontsize=7.6, fontweight="bold", color=ORANGE_DARK,
                 bbox=dict(boxstyle="round,pad=0.25", fc=ORANGE_PALE, ec=ORANGE, lw=0.9))
    axL.annotate(f"Jam Normal (H=75%)\nh↑/h↓ = {hus[idx_a]/hds[idx_a]:.2f}×\n(Sangat hati-hati pulih)",
                 xy=(75, hds[idx_a]), xytext=(42, 4.95),
                 arrowprops=dict(arrowstyle="->", color=BLUE_DARK, lw=1.2),
                 fontsize=7.6, fontweight="bold", color=BLUE_DARK,
                 bbox=dict(boxstyle="round,pad=0.25", fc=BLUE_PALE, ec=BLUE, lw=0.9))

    axL.set_xlim(0, 88)
    axL.set_ylim(4.2, 12.6)
    axL.set_xlabel("Fraksi Kapasitas Cadangan / Headroom H(t) [%]", fontsize=8.5, fontweight="bold", color=INK)
    axL.set_ylabel("Ambang Adaptif (nat)", fontsize=8.5, fontweight="bold", color=INK)
    axL.set_title("A. Adaptasi Ambang terhadap Headroom  [ILUSTRASI Kalibrasi SL-A]", fontsize=9.0, fontweight="bold", color=INK, pad=8)
    axL.legend(frameon=True, facecolor=BG_WHITE, edgecolor=LINE_SOFT, fontsize=7.4, loc="lower left")
    axL.spines["top"].set_visible(False)
    axL.spines["right"].set_visible(False)
    axL.grid(True, ls="--", alpha=0.35, color=LINE_SOFT)

    # --- PANEL KANAN: DIAGRAM LOOP CEPAT (6 DETIK) vs LOOP LAMBAT (2 MENIT) ---
    axR.set_facecolor(BG_WHITE)
    axR.set_xlim(0, 10)
    axR.set_ylim(0, 9.2)
    axR.axis("off")

    # Loop Cepat (Atas — Hijau/Biru)
    box(axR, 0.20, 4.95, 9.60, 4.05, fc=BLUE_PALE, ec=BLUE, lw=1.6, r=0.20, zorder=1)
    axR.text(0.45, 8.68, "B. LOOP CEPAT — SETIAP Δt = 6 DETIK (RINGAN · O(1))", ha="left", va="center",
             fontsize=8.4, fontweight="bold", color=BLUE_DARK)

    fsteps = [
        (0.48, 7.10, "1. /ping 2 target\nper jalur WAN"),
        (3.75, 7.10, "2. Pola y_k & LLR\nℓ(11) / ℓ(lain)"),
        (7.00, 7.10, "3. Perbarui S↓, S↑\n(Pers. 4)"),
        (7.00, 5.30, "4. Bandingkan\nS↓≥h↓* / S↑≥h↑*"),
        (3.75, 5.30, "5. Peta Aksi SRLG\n(hanya bila ubah)"),
        (0.48, 5.30, "6. Remap PCC\nMinimal (Pers. 10)"),
    ]
    for si, (sx, sy, stxt) in enumerate(fsteps):
        scol = GREEN if si >= 4 else BLUE
        sbg = GREEN_PALE if si >= 4 else BG_WHITE
        box(axR, sx, sy, 2.55, 1.15, fc=sbg, ec=scol, lw=1.3, r=0.12, zorder=3)
        axR.text(sx + 1.275, sy + 0.575, stxt, ha="center", va="center", fontsize=7.6, fontweight="bold", color=INK, zorder=4)
    arrow(axR, 3.05, 7.68, 3.72, 7.68, color=BLUE, lw=1.8, ms=12)
    arrow(axR, 6.32, 7.68, 6.98, 7.68, color=BLUE, lw=1.8, ms=12)
    arrow(axR, 8.27, 7.08, 8.27, 6.48, color=BLUE, lw=1.8, ms=12)
    arrow(axR, 6.98, 5.88, 6.32, 5.88, color=GREEN, lw=1.8, ms=12)
    arrow(axR, 3.72, 5.88, 3.05, 5.88, color=GREEN, lw=1.8, ms=12)

    # Panah umpan balik Loop Lambat -> Loop Cepat (Oranye/Biru tegas)
    arrow(axR, 8.27, 3.92, 8.27, 5.26, color=ORANGE, lw=2.6, ms=15)
    axR.text(8.12, 4.46, "Pasok ambang baru\n(h↓*, h↑*) otomatis", ha="right", va="center",
             fontsize=7.4, fontweight="bold", color=ORANGE_DARK,
             bbox=dict(boxstyle="round,pad=0.22", fc=ORANGE_PALE, ec=ORANGE, lw=0.9))

    # Loop Lambat (Bawah — Oranye)
    box(axR, 0.20, 0.25, 9.60, 3.65, fc=ORANGE_PALE, ec=ORANGE, lw=1.6, r=0.20, zorder=1)
    axR.text(0.45, 3.58, "LOOP LAMBAT — SETIAP 120 DETIK (ESTIMASI PARAMETER & NOVELTY)", ha="left", va="center",
             fontsize=8.2, fontweight="bold", color=ORANGE_DARK)

    ssteps = [
        (0.48, 1.55, "Baca Stok NAT (K)\n& Laju Baru (λ)\n→ L = K / λ"),
        (3.75, 1.55, "Hitung Headroom\nH(t) & β(H)\n(Pers. 7)"),
        (7.00, 1.55, "Hitung Ulang\nh↓*(i) & h↑*(i)\n(Pers. 8 & 9)"),
    ]
    for sx, sy, stxt in ssteps:
        box(axR, sx, sy, 2.55, 1.60, fc=BG_WHITE, ec=ORANGE, lw=1.3, r=0.12, zorder=3)
        axR.text(sx + 1.275, sy + 0.80, stxt, ha="center", va="center", fontsize=7.6, fontweight="bold", color=INK, zorder=4)
    arrow(axR, 3.05, 2.35, 3.72, 2.35, color=ORANGE, lw=1.8, ms=12)
    arrow(axR, 6.32, 2.35, 6.98, 2.35, color=ORANGE, lw=1.8, ms=12)

    axR.text(5.0, 0.72, "Catatan desain: distribusi normal q₀ TIDAK diperbarui otomatis di loop lambat,\nmelainkan hanya lewat kalibrasi berlabel agar detektor tidak teracuni degradasi.",
             ha="center", va="center", fontsize=7.1, style="italic", color=SLATE)

    plt.tight_layout(pad=0.35)
    fig.savefig(path, dpi=300, facecolor=BG_WHITE)
    plt.close(fig)
    return path


# ===========================================================================
# ASSET 12 (Slide 12): Peta Aksi Sadar-SRLG & Kuantisasi Minimal-Remap PCC
# ===========================================================================
def gen_12_srlg_minimal_remap():
    path = os.path.join(OUT_DIR, "fig12_srlg_remap.png")
    fig, (axL, axR) = plt.subplots(1, 2, figsize=(12.2, 4.95), dpi=300, gridspec_kw={"width_ratios": [1.05, 1.15]})
    fig.patch.set_facecolor(BG_WHITE)

    # --- PANEL KIRI: 3 ATURAN PETA AKSI SADAR-SRLG ---
    axL.set_facecolor(BG_WHITE)
    axL.set_xlim(0, 10)
    axL.set_ylim(0, 9.2)
    axL.axis("off")
    box(axL, 0.15, 0.15, 9.7, 8.9, fc=BG_SOFT, ec=LINE_SOFT, lw=1.2, r=0.20, zorder=1)
    axL.text(5.0, 8.65, "A. Peta Aksi Berbasis Grup Risiko Bersama (SRLG)", ha="center", va="center",
             fontsize=9.2, fontweight="bold", color=INK)
    axL.text(5.0, 8.20, "Data empiris: P(SL-B buruk | SL-A buruk) = 0,64 (86× peluang dasar)",
             ha="center", va="center", fontsize=7.5, fontweight="bold", color=ORANGE_DARK)

    cases = [
        (5.55, "Aturan 1: Starlink A Dievakuasi", RED_PALE, RED,
         "Alihkan ke FO (2/3 FO, 1/3 SL-B) — BUKAN ke SL-B!",
         [("FO\n2/3", GREEN), ("SL-A\n0", RED), ("SL-B\n1/3", ORANGE)], (1, 0)),
        (3.05, "Aturan 2: Fiber Optic Dievakuasi", ORANGE_PALE, ORANGE,
         "Bagi proporsional ke Starlink sehat (1/2 SL-A, 1/2 SL-B)",
         [("FO\n0", RED), ("SL-A\n1/2", GREEN), ("SL-B\n1/2", GREEN)], (0, 1)),
        (0.55, "Aturan 3: Semua Jalur Dievakuasi", BLUE_PALE, BLUE,
         "Pertahankan rasio nominal (1:1:1) — hindari overload tunggal",
         [("FO\n1/3", ORANGE), ("SL-A\n1/3", ORANGE), ("SL-B\n1/3", ORANGE)], None),
    ]
    for cy, cttl, cbg, cec, cdesc, nodes, move in cases:
        box(axL, 0.45, cy, 9.10, 2.22, fc=BG_WHITE, ec=cec, lw=1.3, r=0.14, zorder=2)
        box(axL, 0.45, cy + 1.72, 9.10, 0.50, fc=cbg, ec=cec, lw=1.0, r=0.12, zorder=3)
        axL.text(0.68, cy + 1.97, cttl, ha="left", va="center", fontsize=8.1, fontweight="bold", color=INK, zorder=4)
        axL.text(0.68, cy + 0.28, cdesc, ha="left", va="center", fontsize=7.4, fontweight="bold", color=SLATE, zorder=4)
        nx_pos = [1.85, 5.00, 8.15]
        for ni, ((ntxt, ncol), nx) in enumerate(zip(nodes, nx_pos)):
            box(axL, nx - 0.95, cy + 0.62, 1.90, 0.90, fc=(GREEN_PALE if ncol == GREEN else RED_PALE if ncol == RED else ORANGE_PALE),
                ec=ncol, lw=1.4, r=0.12, zorder=3)
            axL.text(nx, cy + 1.07, ntxt, ha="center", va="center", fontsize=8.0, fontweight="bold", color=INK, zorder=4)
        if move == (1, 0):
            arrow(axL, 4.02, cy + 1.28, 2.82, cy + 1.28, color=GREEN_DARK, lw=2.2, rad=-0.25)
            axL.text(6.58, cy + 1.07, "JANGAN\nke SL-B!", ha="center", va="center", fontsize=6.6, fontweight="bold", color=RED_DARK)
        elif move == (0, 1):
            arrow(axL, 2.82, cy + 1.28, 4.02, cy + 1.28, color=GREEN_DARK, lw=2.0, rad=-0.22)
            arrow(axL, 2.82, cy + 1.38, 7.18, cy + 1.38, color=GREEN_DARK, lw=1.8, rad=-0.18)

    # --- PANEL KANAN: KUANTISASI HASH MINIMAL-REMAP (PERS. 10) ---
    axR.set_facecolor(BG_WHITE)
    axR.set_xlim(0, 10.6)
    axR.set_ylim(0, 9.2)
    axR.axis("off")
    box(axR, 0.15, 0.15, 10.3, 8.9, fc=BG_SOFT, ec=BLUE, lw=1.3, r=0.20, zorder=1)
    axR.text(5.3, 8.65, "B. Kuantisasi Hash Perubahan Minimal pada PCC (Pers. 10)", ha="center", va="center",
             fontsize=9.2, fontweight="bold", color=BLUE_DARK)
    badge_ilustrasi(axR, 8.15, 8.10, "ILUSTRASI N = 3")

    # Kolom Sebelum (kiri)
    axR.text(2.2, 7.62, "Pemetaan Lama m(t⁻)", ha="center", va="center", fontsize=8.4, fontweight="bold", color=INK)
    before = [("Bucket 3/0", "→ FO", GREEN, GREEN_PALE, 6.25),
              ("Bucket 3/1", "→ SL-A", RED, RED_PALE, 4.70),
              ("Bucket 3/2", "→ SL-B", ORANGE, ORANGE_PALE, 3.15)]
    for bn, bgw, bc, bbg, by in before:
        box(axR, 0.55, by, 3.30, 1.15, fc=bbg, ec=bc, lw=1.5, r=0.14, zorder=3)
        axR.text(2.20, by + 0.76, bn, ha="center", va="center", fontsize=8.6, fontweight="bold", color=INK)
        axR.text(2.20, by + 0.34, bgw, ha="center", va="center", fontsize=8.2, fontweight="bold", color=bc)

    # Kolom Sesudah (kanan)
    axR.text(8.4, 7.62, "Pemetaan Baru m(t)", ha="center", va="center", fontsize=8.4, fontweight="bold", color=GREEN_DARK)
    after = [("Bucket 3/0", "→ FO  (TETAP)", GREEN, GREEN_PALE, 6.25, False),
             ("Bucket 3/1", "→ FO  (1 REMAP!)", BLUE, BLUE_PALE, 4.70, True),
             ("Bucket 3/2", "→ SL-B (TETAP)", ORANGE, ORANGE_PALE, 3.15, False)]
    for bn, bgw, bc, bbg, by, chg in after:
        box(axR, 6.65, by, 3.45, 1.15, fc=bbg, ec=bc, lw=(2.2 if chg else 1.4), r=0.14, zorder=3)
        axR.text(8.37, by + 0.76, bn, ha="center", va="center", fontsize=8.6, fontweight="bold", color=INK)
        axR.text(8.37, by + 0.34, bgw, ha="center", va="center", fontsize=8.2, fontweight="bold", color=bc)

    # Panah perbandingan
    arrow(axR, 3.90, 6.82, 6.60, 6.82, color=GREEN, lw=1.8, ls="--")
    axR.text(5.25, 7.12, "0 perubahan", ha="center", fontsize=7.3, fontweight="bold", color=GREEN_DARK)
    arrow(axR, 3.90, 5.27, 6.60, 5.27, color=BLUE, lw=2.8)
    axR.text(5.25, 5.62, "API-SSL ubah\n1 baris mangle!", ha="center", fontsize=7.5, fontweight="bold", color=BLUE_DARK,
             bbox=dict(boxstyle="round,pad=0.2", fc=BLUE_PALE, ec=BLUE, lw=0.9))
    arrow(axR, 3.90, 3.72, 6.60, 3.72, color=ORANGE, lw=1.8, ls="--")
    axR.text(5.25, 4.02, "0 perubahan", ha="center", fontsize=7.3, fontweight="bold", color=ORANGE_DARK)

    # Kotak ringkasan dampak ke sesi & aktuator pembanding
    box(axR, 0.55, 0.50, 9.55, 2.22, fc=BG_WHITE, ec=GREEN, lw=1.4, r=0.14, zorder=3)
    axR.text(0.80, 2.34, "KEUNGGULAN MINIMAL-REMAP & LINTAS PERANGKAT", fontsize=8.2, fontweight="bold", color=GREEN_DARK)
    axR.text(0.80, 1.32,
             "• Hanya 1 dari 3 bucket dipindah (Σ 1{m_j ≠ m_j(t⁻)} = 1) → menekan frekuensi rekonfigurasi F.\n"
             "• Koneksi baru pada 3/0 & 3/2 tidak terdampak; koneksi lama tetap aman pada jalurnya via NAT.\n"
             "• Operasi pemetaan identik dapat diwujudkan pada MikroTik PCC maupun Linux nftables (jhash).",
             fontsize=7.6, color=INK, va="center", linespacing=1.36)

    plt.tight_layout(pad=0.25)
    fig.savefig(path, dpi=300, facecolor=BG_WHITE)
    plt.close(fig)
    return path


# ===========================================================================
# ASSET 13 (Slide 13): Simulasi Ilustratif Sebelum, Saat, & Setelah Degradasi
# ===========================================================================
def gen_13_simulasi_3fase():
    path = os.path.join(OUT_DIR, "fig13_simulasi_3fase.png")
    fig = plt.figure(figsize=(12.2, 4.95), dpi=300)
    fig.patch.set_facecolor(BG_WHITE)
    gs = fig.add_gridspec(2, 3, height_ratios=[0.98, 1.35], hspace=0.34, wspace=0.16)

    # --- BARIS ATAS: 3 Kartu Snapshot (T1 Sebelum | T2 Saat Degradasi | T3 Setelah Degradasi) ---
    snaps = [
        ("FASE 1 · SEBELUM DEGRADASI (k = 1–3)", GREEN, GREEN_PALE,
         "Semua WAN Sehat · Rasio 1 : 1 : 1",
         "3/0→FO  |  3/1→SL-A  |  3/2→SL-B\nGangguan 1 target (k=2) diabaikan."),
        ("FASE 2 · SAAT DEGRADASI SL-A (k = 4–9)", RED, RED_PALE,
         "Evakuasi SL-A di k=5 → FO 2/3, SL-B 1/3",
         "3/0→FO  |  3/1→FO (remap)  |  3/2→SL-B\nPulih semu k=7–8 ditolak (k=9 reset S↑)."),
        ("FASE 3 · SETELAH DEGRADASI (k ≥ 10)", BLUE, BLUE_PALE,
         "Zona Penyangga Oranye → Pulih Aman 1:1:1",
         "S↑ terakumulasi melewati h↑* adaptif\n→ 3/1 kembali ke SL-A tanpa osilasi."),
    ]
    for i, (ttl, col, pale, line1, line2) in enumerate(snaps):
        axS = fig.add_subplot(gs[0, i])
        axS.set_facecolor(BG_WHITE)
        axS.set_xlim(0, 10)
        axS.set_ylim(0, 4.2)
        axS.axis("off")
        box(axS, 0.1, 0.1, 9.8, 4.0, fc=pale, ec=col, lw=1.6, r=0.18, zorder=1)
        box(axS, 0.1, 3.25, 9.8, 0.85, fc=col, ec=col, r=0.15, zorder=2)
        axS.text(5.0, 3.68, ttl, ha="center", va="center", fontsize=8.0, fontweight="bold", color=BG_WHITE, zorder=3)
        axS.text(5.0, 2.48, line1, ha="center", va="center", fontsize=8.1, fontweight="bold", color=INK, zorder=3)
        box(axS, 0.45, 0.35, 9.10, 1.62, fc=BG_WHITE, ec=col, lw=0.9, r=0.12, zorder=2)
        axS.text(5.0, 1.16, line2, ha="center", va="center", fontsize=7.5, color=SLATE, linespacing=1.35, zorder=3)

    # --- BARIS BAWAH (span 3 kolom): Time-Series Terintegrasi 3 Fase ---
    axT = fig.add_subplot(gs[1, :])
    axT.set_facecolor(BG_WHITE)

    # Timeline 24 siklus ilustratif (k=1..24) dengan porsi koneksi terpapar SL-A: Statis (33%) vs Usulan (0% selama dievakuasi!)
    ks = np.arange(1, 25)
    # Fase degradasi nyata: k=4..6 dan k=9; pulih semu: k=7..8; sehat kembali k=10..24; pemulihan resmi di k=19 (skala terkompresi)
    exp_statis = np.zeros(24)
    exp_statis[[3, 4, 5, 8]] = 33.3  # 1/3 beban terus kena saat SL-A rusak!

    exp_usulan = np.zeros(24)
    exp_usulan[[3, 4]] = 33.3  # Hanya 2 siklus (12 s) sebelum dievakuasi di akhir k=5! Saat kambuh k=9 paparan = 0%!

    # Zona latar 3 fase
    axT.axvspan(0.5, 3.5, color=GREEN_PALE, alpha=0.45, zorder=0)
    axT.axvspan(3.5, 9.5, color=RED_PALE, alpha=0.55, zorder=0)
    axT.axvspan(9.5, 18.5, color=ORANGE_PALE, alpha=0.45, zorder=0)
    axT.axvspan(18.5, 24.5, color=GREEN_PALE, alpha=0.45, zorder=0)

    axT.bar(ks - 0.18, exp_statis, width=0.34, color=RED, alpha=0.85, label="PCC Statis 1:1:1 (tetap kirim 33% saat rusak & kambuh)", zorder=3)
    axT.bar(ks + 0.18, exp_usulan, width=0.34, color=BLUE, alpha=0.92, label="Usulan CUSUM Adaptif (evakuasi k=5 → k=6 & k=9 paparan 0%!)", zorder=4)

    # Garis batas transisi
    axT.axvline(5.5, color=BLUE_DARK, ls="--", lw=1.4, zorder=5)
    axT.axvline(18.5, color=GREEN_DARK, ls="--", lw=1.4, zorder=5)

    axT.text(2.0, 39.5, "Normal\n(1:1:1)", ha="center", va="center", fontsize=7.5, fontweight="bold", color=GREEN_DARK)
    axT.text(6.5, 39.5, "Degradasi + Pulih Semu (k=7–8) + Kambuh (k=9)", ha="center", va="center", fontsize=7.6, fontweight="bold", color=RED_DARK)
    axT.text(14.0, 39.5, "Zona Penyangga Pemulihan (akumulasi S↑ → h↑*)", ha="center", va="center", fontsize=7.6, fontweight="bold", color=ORANGE_DARK)
    axT.text(21.5, 39.5, "Pulih Aman\n(1:1:1)", ha="center", va="center", fontsize=7.5, fontweight="bold", color=GREEN_DARK)

    axT.annotate("Evakuasi SL-A → FO\n(hanya 1 remap)", xy=(5.5, 33.3), xytext=(6.2, 24.0),
                 arrowprops=dict(arrowstyle="->", color=BLUE_DARK, lw=1.3), fontsize=7.4, fontweight="bold", color=BLUE_DARK)
    axT.annotate("Kambuh k=9:\nUsulan = 0% paparan!", xy=(9.18, 1.5), xytext=(10.2, 16.5),
                 arrowprops=dict(arrowstyle="->", color=GREEN_DARK, lw=1.3), fontsize=7.4, fontweight="bold", color=GREEN_DARK)
    axT.annotate("Pemulihan terkonfirmasi\n(S↑ ≥ h↑*)", xy=(18.5, 18.0), xytext=(19.2, 26.5),
                 arrowprops=dict(arrowstyle="->", color=GREEN_DARK, lw=1.2), fontsize=7.3, fontweight="bold", color=GREEN_DARK)

    axT.set_xlim(0.5, 24.5)
    axT.set_ylim(0, 47)
    axT.set_xticks(ks)
    axT.set_xticklabels([f"k={k}" for k in ks], fontsize=7.0, color=INK)
    axT.set_ylabel("Porsi Koneksi Baru ke\nJalur Buruk (%)", fontsize=8.2, fontweight="bold", color=INK)
    axT.set_xlabel("Siklus Pengamatan (k)  —  [ILUSTRASI SKENARIO 3 FASE; durasi zona pemulihan diskalakan agar terbaca dalam 1 grafik]",
                   fontsize=7.8, fontweight="bold", color=SLATE)
    axT.legend(frameon=True, facecolor=BG_WHITE, edgecolor=LINE_SOFT, fontsize=7.5,
               loc="lower center", bbox_to_anchor=(0.5, 1.02), ncol=2)
    axT.spines["top"].set_visible(False)
    axT.spines["right"].set_visible(False)
    axT.grid(axis="y", ls="--", alpha=0.30, color=LINE_SOFT, zorder=0)

    plt.subplots_adjust(left=0.065, right=0.988, top=0.97, bottom=0.12)
    fig.savefig(path, dpi=300, facecolor=BG_WHITE)
    plt.close(fig)
    return path


def generate_all():
    os.makedirs(OUT_DIR, exist_ok=True)
    fns = [
        gen_01_cover_hero,
        gen_02_topologi_pcc_statis,
        gen_03_statis_vs_dinamis,
        gen_04_data_pendahuluan,
        gen_05_perbandingan_metode,
        gen_06_tiga_histeresis,
        gen_07_sota_gap,
        gen_08_kerangka_indikator,
        gen_09_novelty_arsitektur,
        gen_10_aliran_cusum,
        gen_11_ambang_dualoop,
        gen_12_srlg_minimal_remap,
        gen_13_simulasi_3fase,
    ]
    paths = {}
    for fn in fns:
        p = fn()
        paths[fn.__name__] = p
        print("OK:", os.path.basename(p))
    return paths


if __name__ == "__main__":
    generate_all()
