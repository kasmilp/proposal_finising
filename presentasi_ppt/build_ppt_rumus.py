# -*- coding: utf-8 -*-
"""Generator PPT Pendamping Seminar Proposal — Penjelasan Rumus & Contoh Numerik.

Memaparkan seluruh formulasi matematis secara bertahap dari data mentah probe
hingga aksi PCC Router MikroTik, dengan sorotan utama pada NOVELTY penelitian:
penurunan ambang adaptif (h_down*, h_up*) dari komitmen per-koneksi dan headroom.

Seluruh parameter dasar Starlink A, Starlink B, dan FO disinkronkan 100% dengan
Tabel 5 dan Tabel 6 pada `proposal_baru.docx` (19 sesi, ~106 jam efektif).

Run:  .venv\\Scripts\\python.exe presentasi_ppt/build_ppt_rumus.py
Out:  presentasi_ppt/Presentasi_Penjelasan_Rumus_2026.pptx
"""
import math
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from PIL import Image, ImageDraw
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

BASE = os.path.dirname(os.path.abspath(__file__))
ASSETS_SEMPRO = os.path.join(BASE, "assets_sempro")
ASSETS = os.path.join(BASE, "assets_rumus")
OUT = os.path.join(BASE, "Presentasi_Penjelasan_Rumus_2026.pptx")

# ---------------------------------------------------------------------------
# Palette: Unhas Crimson Editorial (selaras 100% dengan build_ppt_konsep.py)
# ---------------------------------------------------------------------------
IVORY = "FAF9F6"
WHITE = "FFFFFF"
MIST = "F1F2F4"
BORDER = "E1DFDA"

CRIMSON = "8B1E24"
CRIMSON_DARK = "5E1216"
CRIMSON_SOFT = "F4DDDD"
CRIMSON_PALE = "FBF2F2"

OBSIDIAN = "161B22"
SLATE = "424D59"
MUTED = "76828E"

STEEL = "1B4D7A"
STEEL_PALE = "EDF3F9"
EMERALD = "1B6B4F"
EMERALD_PALE = "ECF6F1"
GOLD = "B07B22"
GOLD_PALE = "FBF5E8"
GOLD_LIGHT = "E8C37A"

FONT = "Segoe UI"
MONO = "Consolas"

SW, SH = 13.333, 7.5
MX = 0.62
TOTAL = 10


def rgb(hx):
    return RGBColor.from_string(hx)


# ---------------------------------------------------------------------------
# Model Matematika (100% sinkron dengan proposal_baru.docx)
# ---------------------------------------------------------------------------
Q0_SL_A = 0.00674
P1 = 0.25
DT = 6.0
L_11 = math.log(1.0 - P1 + P1 / Q0_SL_A)          # +3.633
L_OTH = math.log(1.0 - P1)                        # -0.288
Q1_11 = P1 + (1.0 - P1) * Q0_SL_A
D_DOWN = Q1_11 * L_11 + (1.0 - Q1_11) * L_OTH     # 0.7124
D_UP = Q0_SL_A * (-L_11) + (1.0 - Q0_SL_A) * (-L_OTH)  # 0.2613

C_SEHAT = 200.0
C_I = 100.0
W_I = 1.0 / 3.0
K_CONN = 900.0
LAM = 15.0
L_BAR = K_CONN / LAM                              # 60 s
G_BAR = 120.0
E_MIN = (L_BAR * G_BAR) / (L_BAR + G_BAR)         # 40 s
NU_DOWN = 1.0 / 3600.0
NU_UP = 1.0 / 3600.0
TAU_FP = 180.0
TAU_EV = 60.0
EPS_H = 0.05
BETA_0 = 0.05


def compute_thresholds(H_val):
    beta_H = BETA_0 / (H_val + EPS_H)
    cs_d = beta_H * C_I * TAU_FP
    ct_d = LAM * W_I * DT * E_MIN
    h_d = math.log((cs_d * D_DOWN) / (NU_DOWN * DT * ct_d))

    cs_u = LAM * W_I * TAU_EV * E_MIN
    ct_u = beta_H * C_I * DT
    h_u = math.log((cs_u * D_UP) / (NU_UP * DT * ct_u))
    return beta_H, h_d, h_u, cs_d, ct_d, cs_u, ct_u


BETA_A, HD_A, HU_A, CSD_A, CTD_A, CSU_A, CTU_A = compute_thresholds(0.75)
BETA_B, HD_B, HU_B, CSD_B, CTD_B, CSU_B, CTU_B = compute_thresholds(0.10)

SAMPLES_12 = [
    (1,  44, False,  57, False, "Normal"),
    (2,  92, False,  59, False, "Lonjakan T1 saja (diabaikan)"),
    (3,  46, False,  58, False, "Normal kembali"),
    (4, 118, False, 132, False, "Degradasi mulai (kedua target)"),
    (5, None, True, 145, False, "T1 loss, T2 lonjakan"),
    (6, None, True, None, True, "Kedua target loss"),
    (7,  47, False,  60, False, "Sesaat baik (pulih semu #1)"),
    (8,  48, False,  59, False, "Sesaat baik (pulih semu #2)"),
    (9, 125, False, 140, False, "Degradasi kambuh!"),
    (10, 45, False,  58, False, "Hujan reda -> pulih sungguhan"),
    (11, 46, False,  57, False, "Stabil normal"),
    (12, 44, False,  58, False, "Stabil normal"),
]


def simulate_cusum(h_d, h_u):
    med1, med2 = 45.0, 58.0
    status = "SEHAT"
    sd, su = 0.0, 0.0
    rows = []
    for k, r1, lo1, r2, lo2, note in SAMPLES_12:
        b1 = 1 if (lo1 or (r1 is not None and r1 - med1 > 30)) else 0
        b2 = 1 if (lo2 or (r2 is not None and r2 - med2 > 30)) else 0
        yk = f"{b1}{b2}"
        ll = L_11 if yk == "11" else L_OTH
        sd = max(0.0, sd + ll)
        su = max(0.0, su - ll)
        ev = None
        if status == "SEHAT" and sd >= h_d:
            status = "DIEVAKUASI"
            ev = "EVAKUASI"
            rows.append((k, yk, ll, sd, su, status, ev))
            sd, su = 0.0, 0.0
            continue
        elif status == "DIEVAKUASI" and su >= h_u:
            status = "SEHAT"
            ev = "PULIH"
            rows.append((k, yk, ll, sd, su, status, ev))
            sd, su = 0.0, 0.0
            continue
        rows.append((k, yk, ll, sd, su, status, ev))
    return rows


# ---------------------------------------------------------------------------
# Generator Aset: Persamaan Mathtext PNG + Grafik Data Matplotlib (300 DPI)
# ---------------------------------------------------------------------------
def render_eq(filename, tex, fontsize=18, color="#161B22", bg="#FFFFFF", pad=0.14):
    path = os.path.join(ASSETS, filename)
    plt.rcParams["mathtext.fontset"] = "stix"
    fig = plt.figure(figsize=(0.1, 0.1), dpi=320)
    fig.patch.set_facecolor(bg)
    txt = fig.text(0, 0, tex, fontsize=fontsize, color=color, ha="left", va="bottom")
    fig.canvas.draw()
    bbox = txt.get_window_extent(renderer=fig.canvas.get_renderer())
    w_in = bbox.width / 320.0 + pad * 2
    h_in = bbox.height / 320.0 + pad * 2
    plt.close(fig)

    fig = plt.figure(figsize=(w_in, h_in), dpi=320)
    fig.patch.set_facecolor(bg)
    fig.text(0.5, 0.5, tex, fontsize=fontsize, color=color, ha="center", va="center")
    fig.savefig(path, dpi=320, facecolor=bg, edgecolor="none")
    plt.close(fig)
    return path


def render_eq_llr(filename, bg="#FFFFFF"):
    """Render persamaan piecewise LLR dua nilai dengan tanda kurung kurawal rapi."""
    path = os.path.join(ASSETS, filename)
    plt.rcParams["mathtext.fontset"] = "stix"
    fig, ax = plt.subplots(figsize=(6.2, 1.35), dpi=320)
    fig.patch.set_facecolor(bg)
    ax.set_facecolor(bg)
    ax.axis("off")
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 2.4)
    ax.text(0.1, 1.20, r"$\ell(y) = \ln\frac{q_1(y)}{q_0(y)} =$", fontsize=16, color="#161B22", va="center", ha="left")
    ax.text(2.85, 1.18, r"$\{$", fontsize=44, color="#8B1E24", va="center", ha="center", fontweight="light")
    ax.text(3.30, 1.66, r"$\ln\!\left(1 - p_1 + \frac{p_1}{q_0(11)}\right),\quad y = 11$", fontsize=15, color="#8B1E24", va="center", ha="left")
    ax.text(3.30, 0.62, r"$\ln(1 - p_1),\qquad\qquad\quad\; y \neq 11$", fontsize=15, color="#1B6B4F", va="center", ha="left")
    plt.subplots_adjust(left=0.01, right=0.99, top=0.97, bottom=0.03)
    fig.savefig(path, dpi=320, facecolor=bg, edgecolor="none")
    plt.close(fig)
    return path


def generate_all_assets():
    os.makedirs(ASSETS, exist_ok=True)
    plt.rcParams["font.sans-serif"] = ["Segoe UI", "DejaVu Sans"]
    plt.rcParams["axes.edgecolor"] = "#D5D2CC"
    plt.rcParams["axes.linewidth"] = 0.9

    eqs = {}
    # Rumus 1: Binerisasi
    eqs["eq1_bin"] = render_eq(
        "eq1_bin.png",
        r"$b_{k,g} = \mathbf{1}\{\mathrm{hilang}_{k,g}\} \;\vee\; \mathbf{1}\{\mathrm{RTT}_{k,g} - \mathrm{med}_W(\mathrm{RTT}_g) > 30\ \mathrm{ms}\}$",
        fontsize=17, color="#161B22", bg="#FFFFFF",
    )
    # Rumus 2: Model campuran q1 & LLR dua nilai
    eqs["eq2_q1"] = render_eq(
        "eq2_q1.png",
        r"$q_1(y) = p_1\,\mathbf{1}\{y=11\} + (1 - p_1)\,q_0(y)$",
        fontsize=16, color="#161B22", bg="#FFFFFF",
    )
    eqs["eq2_llr"] = render_eq_llr("eq2_llr.png", bg="#FFFFFF")
    # Rumus 3: CUSUM dua arah & tunda Lorden
    eqs["eq3_cusum"] = render_eq(
        "eq3_cusum.png",
        r"$S_k^{\downarrow} = \max\!\left(0,\; S_{k-1}^{\downarrow} + \ell(y_k)\right), \qquad S_k^{\uparrow} = \max\!\left(0,\; S_{k-1}^{\uparrow} - \ell(y_k)\right)$",
        fontsize=16.5, color="#161B22", bg="#FFFFFF",
    )
    eqs["eq3_tau"] = render_eq(
        "eq3_tau.png",
        r"$\tau \approx \frac{h}{D}\,\Delta t, \qquad D^{\downarrow} = \mathrm{KL}(q_1 \parallel q_0), \qquad D^{\uparrow} = \mathrm{KL}(q_0 \parallel q_1)$",
        fontsize=15.5, color="#1B4D7A", bg="#EDF3F9",
    )
    # Rumus 4: Ambang dasar orde-pertama & Hukum Little
    eqs["eq4_base"] = render_eq(
        "eq4_base.png",
        r"$h^{*} \approx \ln\!\left(\frac{C_{\mathrm{salah}}\, D}{\nu\, \Delta t\, C_{\mathrm{tunda}}}\right)$",
        fontsize=20, color="#8B1E24", bg="#FBF2F2",
    )
    eqs["eq4_little"] = render_eq(
        "eq4_little.png",
        r"$\bar{L} = \frac{K}{\lambda} = \frac{900}{15} = 60\ \mathrm{s}, \qquad \mathrm{E}[\min(L, G)] \approx \frac{\bar{L}\bar{G}}{\bar{L}+\bar{G}} = \frac{60 \times 120}{60 + 120} = 40\ \mathrm{s}$",
        fontsize=14.5, color="#161B22", bg="#FFFFFF",
    )
    # Rumus 5: Headroom, beta(H), h_down*, h_up* (NOVELTY)
    eqs["eq5_headroom"] = render_eq(
        "eq5_headroom.png",
        r"$H(t) = \max\!\left(0,\; \frac{C_{\mathrm{sehat}}(t) - B(t)}{C_{\mathrm{sehat}}(t)}\right), \qquad \beta(H) = \frac{\beta_0}{H + \varepsilon_H}$",
        fontsize=15.5, color="#161B22", bg="#FFFFFF",
    )
    eqs["eq5_hdown"] = render_eq(
        "eq5_hdown.png",
        r"$h^{\downarrow*}(i) \approx \ln\!\left(\frac{\beta(H)\; c_i\; \tau_{fp}\; D^{\downarrow}}{\nu^{\downarrow}\; (\Delta t)^2\; \lambda\; w_i\; \mathrm{E}[\min(L,G)]}\right)$",
        fontsize=16, color="#8B1E24", bg="#FBF2F2",
    )
    eqs["eq5_hup"] = render_eq(
        "eq5_hup.png",
        r"$h^{\uparrow*}(i) \approx \ln\!\left(\frac{\lambda\; w_i\; \tau_{ev}\; \mathrm{E}[\min(L,G)]\; D^{\uparrow}}{\nu^{\uparrow}\; (\Delta t)^2\; \beta(H)\; c_i}\right)$",
        fontsize=16, color="#1B6B4F", bg="#ECF6F1",
    )
    # Rumus 6: Kuantisasi minimal remap
    eqs["eq6_remap"] = render_eq(
        "eq6_remap.png",
        r"$m(t) = \mathrm{arg\,min}_{m:\; |m^{-1}(i)| = n_i} \sum_{j=1}^{N} \mathbf{1}\{m_j \neq m_j(t^{-})\}, \qquad n_i = Q_N(w_i), \quad \sum_i n_i = N$",
        fontsize=15.5, color="#161B22", bg="#FFFFFF",
    )

    # ------------------------------------------------------------------
    # Chart 1 (Slide 4): Asimetri Informasi Bawaan LLR & Divergensi
    # ------------------------------------------------------------------
    ch1 = os.path.join(ASSETS, "chart_llr_asimetri.png")
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(7.0, 3.0), dpi=300,
                                   gridspec_kw={"width_ratios": [1.05, 1.15]})
    fig.patch.set_facecolor("#FFFFFF")

    # Panel kiri: LLR per pola (Starlink A)
    labels_p = ["Pola 11\n(Kedua target\nburuk)", "Pola 00 / 10 / 01\n(Normal atau\n1 target saja)"]
    vals_p = [L_11, L_OTH]
    cols_p = ["#8B1E24", "#1B6B4F"]
    bars = ax1.barh(labels_p, vals_p, color=cols_p, height=0.48, edgecolor="none")
    ax1.axvline(0, color="#161B22", lw=1.0)
    ax1.set_xlim(-1.45, 5.55)
    ax1.set_title("Bobot Bukti LLR per Siklus\n(Starlink A, nat)", fontsize=9.8, fontweight="bold", color="#161B22", pad=8)
    ax1.tick_params(axis="both", labelsize=8.5, colors="#424D59")
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)
    ax1.grid(axis="x", linestyle="--", alpha=0.35, color="#76828E")
    ax1.text(L_11 + 0.14, 0, f"+{L_11:.3f}\n(12,6× kuat)", va="center", ha="left",
             fontsize=8.3, fontweight="bold", color="#8B1E24")
    ax1.text(L_OTH - 0.12, 1, f"{L_OTH:.3f}", va="center", ha="right",
             fontsize=8.5, fontweight="bold", color="#1B6B4F")
    ax1.invert_yaxis()

    # Panel kanan: Divergensi D_down vs D_up pada 3 WAN (Tabel 6)
    links = ["Starlink A", "Starlink B", "Fiber Optic"]
    d_dn = [0.71, 0.74, 1.90]
    d_up = [0.26, 0.26, 0.29]
    x = np.arange(len(links))
    w = 0.34
    ax2.bar(x - w/2, d_dn, w, label=r"$D^{\downarrow}$ (Evakuasi)", color="#8B1E24")
    ax2.bar(x + w/2, d_up, w, label=r"$D^{\uparrow}$ (Pemulihan)", color="#1B4D7A")
    for i in range(len(links)):
        ax2.text(x[i] - w/2, d_dn[i] + 0.05, f"{d_dn[i]:.2f}", ha="center", va="bottom", fontsize=8.0, fontweight="bold", color="#8B1E24")
        ax2.text(x[i] + w/2, d_up[i] + 0.05, f"{d_up[i]:.2f}", ha="center", va="bottom", fontsize=8.0, fontweight="bold", color="#1B4D7A")
    ax2.set_xticks(x)
    ax2.set_xticklabels(links, fontsize=8.5, color="#161B22")
    ax2.set_ylim(0, 2.30)
    ax2.set_ylabel("Divergensi KL (nat/siklus)", fontsize=8.5, color="#424D59")
    ax2.set_title("Asimetri Informasi pada 3 WAN\n(Data Aktual Tabel 6)", fontsize=9.8, fontweight="bold", color="#161B22", pad=8)
    ax2.legend(frameon=False, fontsize=8.0, loc="upper left")
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)
    ax2.grid(axis="y", linestyle="--", alpha=0.35, color="#76828E")

    plt.tight_layout(pad=1.0)
    fig.savefig(ch1, dpi=300, facecolor="#FFFFFF")
    plt.close(fig)
    eqs["chart_llr"] = ch1

    # ------------------------------------------------------------------
    # Chart 2 (Slide 7): Kurva Ambang Adaptif terhadap Headroom H(t)
    # ------------------------------------------------------------------
    ch2 = os.path.join(ASSETS, "chart_adaptif_headroom.png")
    Hs = np.linspace(0.02, 0.85, 200)
    hds, hus, ratios = [], [], []
    for hv in Hs:
        _, hd, hu, *_ = compute_thresholds(hv)
        hds.append(hd)
        hus.append(hu)
        ratios.append(hu / hd)

    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(5.5, 4.55), dpi=300, sharex=True,
                                   gridspec_kw={"height_ratios": [1.35, 1.0]})
    fig.patch.set_facecolor("#FFFFFF")

    # Atas: h_up* dan h_down* vs H(%)
    ax1.plot(Hs * 100, hus, color="#1B6B4F", lw=2.4, label=r"Ambang Pemulihan $h^{\uparrow*}$")
    ax1.plot(Hs * 100, hds, color="#8B1E24", lw=2.4, label=r"Ambang Evakuasi $h^{\downarrow*}$")
    ax1.fill_between(Hs * 100, hds, hus, color="#FBF5E8", alpha=0.65, label="Zona Penyangga Asimetris")

    # Titik Kondisi A (75%) dan Kondisi B (10%)
    for hx, hy_d, hy_u, lbl, col in [
        (75, HD_A, HU_A, "A: Normal\n(75%)", "#1B4D7A"),
        (10, HD_B, HU_B, "B: Sibuk\n(10%)", "#B07B22"),
    ]:
        ax1.axvline(hx, color=col, ls=":", lw=1.3, alpha=0.85)
        ax1.scatter([hx, hx], [hy_d, hy_u], color=["#8B1E24", "#1B6B4F"], s=38, zorder=5, edgecolors="#FFFFFF", lw=0.8)
    ax1.annotate(f"h↑ = {HU_A:.2f}", (75, HU_A), xytext=(58, HU_A + 0.65), fontsize=8.1, fontweight="bold", color="#1B6B4F")
    ax1.annotate(f"h↓ = {HD_A:.2f}", (75, HD_A), xytext=(58, HD_A - 1.00), fontsize=8.1, fontweight="bold", color="#8B1E24")
    ax1.annotate(f"h↑ = {HU_B:.2f}", (10, HU_B), xytext=(15, HU_B + 0.95),
                 arrowprops=dict(arrowstyle="->", color="#1B6B4F", lw=0.9),
                 fontsize=8.1, fontweight="bold", color="#1B6B4F")
    ax1.annotate(f"h↓ = {HD_B:.2f}", (10, HD_B), xytext=(15, HD_B - 1.55),
                 arrowprops=dict(arrowstyle="->", color="#8B1E24", lw=0.9),
                 fontsize=8.1, fontweight="bold", color="#8B1E24")

    ax1.set_ylim(4.4, 12.6)
    ax1.set_ylabel("Nilai Ambang (nat)", fontsize=8.8, color="#424D59", fontweight="bold")
    ax1.set_title("Adaptasi Otomatis Ambang terhadap Headroom H(t)", fontsize=10.0, fontweight="bold", color="#161B22", pad=6)
    ax1.legend(frameon=False, fontsize=7.8, loc="upper left", ncol=1)
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)
    ax1.grid(True, ls="--", alpha=0.3, color="#76828E")

    # Bawah: Rasio asimetri h_up*/h_down*
    ax2.plot(Hs * 100, ratios, color="#1B4D7A", lw=2.3)
    ax2.axhline(1.0, color="#76828E", ls="--", lw=1.0, label="Simetris (rasio = 1,0×)")
    ax2.scatter([75, 10], [HU_A / HD_A, HU_B / HD_B], color=["#1B4D7A", "#B07B22"], s=42, zorder=5, edgecolors="#FFFFFF", lw=0.8)
    ax2.axvline(75, color="#1B4D7A", ls=":", lw=1.3, alpha=0.85)
    ax2.axvline(10, color="#B07B22", ls=":", lw=1.3, alpha=0.85)
    ax2.annotate(f"Kondisi A: {HU_A/HD_A:.2f}×", (75, HU_A/HD_A), xytext=(48, HU_A/HD_A - 0.30),
                 arrowprops=dict(arrowstyle="->", color="#1B4D7A", lw=0.9),
                 fontsize=8.2, fontweight="bold", color="#1B4D7A")
    ax2.annotate(f"Kondisi B: {HU_B/HD_B:.2f}×", (10, HU_B/HD_B), xytext=(17, HU_B/HD_B - 0.14),
                 arrowprops=dict(arrowstyle="->", color="#B07B22", lw=0.9),
                 fontsize=8.2, fontweight="bold", color="#B07B22")
    ax2.set_ylim(0.85, 2.08)
    ax2.set_xlim(0, 86)
    ax2.set_xlabel("Fraksi Kapasitas Cadangan / Headroom H(t) [%]", fontsize=8.8, color="#424D59", fontweight="bold")
    ax2.set_ylabel("Rasio h↑* / h↓*", fontsize=8.8, color="#424D59", fontweight="bold")
    ax2.legend(frameon=False, fontsize=7.8, loc="lower right")
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)
    ax2.grid(True, ls="--", alpha=0.3, color="#76828E")

    plt.tight_layout(pad=0.8)
    fig.savefig(ch2, dpi=300, facecolor="#FFFFFF")
    plt.close(fig)
    eqs["chart_headroom"] = ch2

    # ------------------------------------------------------------------
    # Chart 3 (Slide 8): Simulasi 12 Siklus Data Mentah (Kondisi A vs B)
    # ------------------------------------------------------------------
    ch3 = os.path.join(ASSETS, "chart_simulasi_12siklus.png")
    rows_A = simulate_cusum(HD_A, HU_A)
    rows_B = simulate_cusum(HD_B, HU_B)
    ks = [r[0] for r in rows_A]
    sd_A = [r[3] for r in rows_A]
    su_A = [r[4] for r in rows_A]
    sd_B = [r[3] for r in rows_B]
    su_B = [r[4] for r in rows_B]

    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(6.35, 4.75), dpi=300, sharex=True,
                                   gridspec_kw={"height_ratios": [1.40, 1.0]})
    fig.patch.set_facecolor("#FFFFFF")

    # Highlight area degradasi nyata (k=4..6 dan k=9)
    for ax in (ax1, ax2):
        ax.axvspan(3.6, 6.4, color="#FBF2F2", alpha=0.95, zorder=0)
        ax.axvspan(8.6, 9.4, color="#FBF2F2", alpha=0.95, zorder=0)
        ax.axvspan(6.6, 8.4, color="#FBF5E8", alpha=0.75, zorder=0)

    # Panel atas: Statistik Degradasi S_down
    ax1.plot(ks, sd_A, "-o", color="#8B1E24", lw=2.2, ms=5.5, label=r"$S_k^{\downarrow}$ Normal (A)")
    ax1.plot(ks, sd_B, "--s", color="#B07B22", lw=2.0, ms=5.0, label=r"$S_k^{\downarrow}$ Sibuk (B)")
    ax1.axhline(HD_A, color="#8B1E24", ls=":", lw=1.4, label=f"$h^{{\\downarrow*}}$ A = {HD_A:.2f}")
    ax1.axhline(HD_B, color="#B07B22", ls=":", lw=1.4, label=f"$h^{{\\downarrow*}}$ B = {HD_B:.2f}")

    ax1.annotate("k=2: Pola '10'\ndiabaikan", xy=(2, 0.15), xytext=(1.0, 3.2),
                 arrowprops=dict(arrowstyle="->", color="#424D59", lw=1.0),
                 fontsize=7.6, color="#424D59", fontweight="bold")
    ax1.annotate("A Evakuasi\n(k=5, 12 s)", xy=(5, 7.27), xytext=(2.6, 9.5),
                 arrowprops=dict(arrowstyle="->", color="#8B1E24", lw=1.2),
                 fontsize=7.8, color="#8B1E24", fontweight="bold")
    ax1.annotate("B Evakuasi\n(k=6, 18 s)", xy=(6, 10.90), xytext=(7.2, 10.2),
                 arrowprops=dict(arrowstyle="->", color="#B07B22", lw=1.2),
                 fontsize=7.8, color="#B07B22", fontweight="bold")

    ax1.set_ylim(-0.5, 12.6)
    ax1.set_ylabel(r"Statistik Degradasi $S_k^{\downarrow}$", fontsize=8.6, color="#161B22", fontweight="bold")
    ax1.set_title("Jejak CUSUM Dua Arah pada 12 Siklus Data Mentah Starlink A", fontsize=9.8, fontweight="bold", color="#161B22", pad=26)
    ax1.legend(frameon=True, facecolor="#FFFFFF", edgecolor="#E1DFDA", fontsize=7.4,
               loc="lower center", bbox_to_anchor=(0.5, 1.01), ncol=4, columnspacing=1.0, handlelength=1.8)
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)
    ax1.grid(True, ls="--", alpha=0.3, color="#76828E")

    # Panel bawah: Statistik Pemulihan S_up (fokus k=6..12)
    ax2.plot(ks, su_A, "-o", color="#1B6B4F", lw=2.2, ms=5.5, label=r"$S_k^{\uparrow}$ (Bukti Pemulihan)")
    ax2.annotate("Pulih semu (k=7–8)\nS↑ = 0,58 << 9,15", xy=(8, 0.58), xytext=(3.8, 1.55),
                 arrowprops=dict(arrowstyle="->", color="#B07B22", lw=1.1),
                 fontsize=7.6, color="#B07B22", fontweight="bold")
    ax2.annotate("k=9: 1 sampel '11'\nmereset S↑ → 0!", xy=(9, 0.05), xytext=(7.45, 1.72),
                 arrowprops=dict(arrowstyle="->", color="#8B1E24", lw=1.1),
                 fontsize=7.6, color="#8B1E24", fontweight="bold")
    ax2.annotate("k=10–12: Pulih sungguhan\n(B pulih 6 siklus lebih cepat)", xy=(11.2, 0.65), xytext=(9.25, 1.15),
                 arrowprops=dict(arrowstyle="->", color="#1B6B4F", lw=1.0),
                 fontsize=7.3, color="#1B6B4F", fontweight="bold")

    ax2.set_xticks(ks)
    ax2.set_xticklabels([f"k={k}\n({r[1]})" for k, r in zip(ks, rows_A)], fontsize=7.6, color="#161B22")
    ax2.set_ylim(-0.15, 2.35)
    ax2.set_ylabel(r"Statistik Pulih $S_k^{\uparrow}$", fontsize=8.6, color="#161B22", fontweight="bold")
    ax2.set_xlabel("Siklus Pengamatan k & Pola (y_k)", fontsize=8.6, color="#424D59", fontweight="bold")
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)
    ax2.grid(True, ls="--", alpha=0.3, color="#76828E")

    plt.tight_layout(pad=0.8)
    fig.savefig(ch3, dpi=300, facecolor="#FFFFFF")
    plt.close(fig)
    eqs["chart_simulasi"] = ch3

    return eqs


# ---------------------------------------------------------------------------
# Primitif Layout PPT (Identik Gaya dengan build_ppt_konsep.py)
# ---------------------------------------------------------------------------
def set_bg(slide, color):
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = rgb(color)


def rect(slide, x, y, w, h, fill=WHITE, line=None, radius=0.0, line_w=0.75):
    st = MSO_SHAPE.ROUNDED_RECTANGLE if radius > 0 else MSO_SHAPE.RECTANGLE
    shp = slide.shapes.add_shape(st, Inches(x), Inches(y), Inches(w), Inches(h))
    if radius > 0:
        shp.adjustments[0] = radius
    if fill is None:
        shp.fill.background()
    else:
        shp.fill.solid()
        shp.fill.fore_color.rgb = rgb(fill)
    if line is None:
        shp.line.fill.background()
    else:
        shp.line.color.rgb = rgb(line)
        shp.line.width = Pt(line_w)
    shp.shadow.inherit = False
    shp.text_frame.text = ""
    return shp


def text(slide, x, y, w, h, s, size=11, color=OBSIDIAN, bold=False, italic=False,
         font=FONT, align=PP_ALIGN.LEFT, valign=MSO_ANCHOR.TOP, ls=1.12, spacing=None):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.auto_size = None
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = Inches(0)
    tf.vertical_anchor = valign
    p = tf.paragraphs[0]
    p.alignment = align
    p.line_spacing = ls
    r = p.add_run()
    r.text = s
    r.font.size = Pt(size)
    r.font.bold = bold
    r.font.italic = italic
    r.font.name = font
    r.font.color.rgb = rgb(color)
    if spacing is not None:
        r._r.get_or_add_rPr().set("spc", str(spacing))
    return tb


def bullets(slide, x, y, w, h, lines, size=9.6, color=SLATE, font=FONT,
            ls=1.20, sa=4.5, bold=False, prefix="▪ "):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.auto_size = None
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = Inches(0)
    for i, ln in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.line_spacing = ls
        p.space_after = Pt(sa)
        r = p.add_run()
        r.text = (prefix + ln) if prefix else ln
        r.font.size = Pt(size)
        r.font.bold = bold
        r.font.name = font
        r.font.color.rgb = rgb(color)
    return tb


def badge(slide, x, y, w, h, label, fill=CRIMSON, fg=WHITE, size=8.4):
    shp = rect(slide, x, y, w, h, fill=fill, radius=0.45)
    tf = shp.text_frame
    tf.word_wrap = False
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = Inches(0)
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    r = p.add_run()
    r.text = label
    r.font.size = Pt(size)
    r.font.bold = True
    r.font.name = FONT
    r.font.color.rgb = rgb(fg)
    return shp


def picture_fit(slide, path, x, y, max_w, max_h, framed=False, pad=0.05, bg=WHITE, line=BORDER):
    with Image.open(path) as im:
        iw, ih = im.size
    ratio = iw / float(ih)
    w, h = max_w, max_w / ratio
    if h > max_h:
        h, w = max_h, max_h * ratio
    cx = x + (max_w - w) / 2.0
    cy = y + (max_h - h) / 2.0
    if framed:
        rect(slide, x, y, max_w, max_h, fill=bg, line=line, radius=0.04)
    slide.shapes.add_picture(path, Inches(cx), Inches(cy), width=Inches(w), height=Inches(h))
    return cx, cy, w, h


def eq_box(slide, path, x, y, w, h, bg=WHITE, line=BORDER, accent=None, label=None, label_color=CRIMSON):
    rect(slide, x, y, w, h, fill=bg, line=line, radius=0.04, line_w=0.9)
    if accent:
        rect(slide, x, y, 0.07, h, fill=accent)
    top_pad = 0.08
    if label:
        text(slide, x + 0.18, y + 0.07, w - 0.30, 0.22, label, size=8.0, color=label_color, bold=True, spacing=80)
        top_pad = 0.28
    picture_fit(slide, path, x + 0.18, y + top_pad, w - 0.32, h - top_pad - 0.08, framed=False)


def chrome(slide, section, title, subtitle, num):
    set_bg(slide, IVORY)
    rect(slide, 0, 0, SW, 0.06, fill=BORDER)
    rect(slide, 0, 0, SW * (num / float(TOTAL)), 0.06, fill=CRIMSON)

    text(slide, MX, 0.20, 7.2, 0.22, section.upper(), size=8.3, color=CRIMSON, bold=True, spacing=130)
    text(slide, MX, 0.42, 11.4, 0.44, title, size=20.5, color=OBSIDIAN, bold=True, ls=1.02)
    text(slide, MX, 0.90, 11.5, 0.34, subtitle, size=9.6, color=SLATE, ls=1.10)

    text(slide, SW - MX - 1.1, 0.20, 1.1, 0.24, f"{num:02d} / {TOTAL:02d}",
         size=9.2, color=MUTED, bold=True, font=MONO, align=PP_ALIGN.RIGHT)
    rect(slide, MX, 1.32, SW - 2 * MX, 0.015, fill=BORDER)

    rect(slide, MX, 7.08, SW - 2 * MX, 0.012, fill=BORDER)
    text(slide, MX, 7.14, 9.6, 0.24,
         "Lampiran Teknis Seminar Proposal · Kasmil Papalia (D082252011) · Magister Teknik Informatika · Unhas",
         size=7.8, color=MUTED)
    text(slide, SW - MX - 2.6, 7.14, 2.6, 0.24, "Formulasi Rumus & Contoh Numerik",
         size=7.8, color=CRIMSON, bold=True, align=PP_ALIGN.RIGHT)


def clean_table(slide, x, y, w, col_w, headers, rows, hdr_fill=OBSIDIAN,
                hdr_fg=WHITE, row_h=0.33, sz=8.3, hi_rows=None, mono_cols=None,
                aligns=None):
    mono_cols = mono_cols or set()
    hi_rows = hi_rows or {}
    aligns = aligns or {}
    rect(slide, x, y, w, 0.30, fill=hdr_fill)
    cx = x + 0.06
    for j, (htxt, cw) in enumerate(zip(headers, col_w)):
        text(slide, cx, y + 0.05, cw - 0.08, 0.20, htxt, size=7.7, color=hdr_fg,
             bold=True, align=aligns.get(j, PP_ALIGN.LEFT))
        cx += cw
    yy = y + 0.31
    for i, rvals in enumerate(rows):
        if i in hi_rows:
            bg, fg_hi = hi_rows[i]
        else:
            bg, fg_hi = (WHITE if i % 2 == 0 else MIST), None
        rect(slide, x, yy, w, row_h, fill=bg, line=BORDER, line_w=0.45)
        cx = x + 0.06
        for j, (val, cw) in enumerate(zip(rvals, col_w)):
            col = fg_hi if fg_hi else (OBSIDIAN if j == 0 else SLATE)
            text(slide, cx, yy + 0.04, cw - 0.08, row_h - 0.06, val,
                 size=sz, color=col, bold=(j == 0 or fg_hi is not None),
                 font=(MONO if j in mono_cols else FONT),
                 align=aligns.get(j, PP_ALIGN.LEFT), valign=MSO_ANCHOR.MIDDLE)
            cx += cw
        yy += row_h
    return yy


# ---------------------------------------------------------------------------
# Slide 01 — Sampul
# ---------------------------------------------------------------------------
def slide_01_cover(prs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    set_bg(s, IVORY)

    panel_p = os.path.join(ASSETS_SEMPRO, "cover_panel.png")
    logo_p = os.path.join(ASSETS_SEMPRO, "logo_unhas.png")

    panel_x = 8.82
    if os.path.exists(panel_p):
        s.shapes.add_picture(panel_p, Inches(panel_x), 0, width=Inches(SW - panel_x), height=Inches(SH))
    else:
        rect(s, panel_x, 0, SW - panel_x, SH, fill=OBSIDIAN)
    rect(s, panel_x - 0.04, 0, 0.04, SH, fill=GOLD)
    rect(s, 0, 0, 0.16, SH, fill=CRIMSON)

    badge(s, 0.78, 0.76, 3.60, 0.32, "PENDAMPING TEKNIS · PENJELASAN RUMUS", fill=CRIMSON_PALE, fg=CRIMSON, size=8.4)
    text(s, 0.78, 1.24, 7.65, 2.20,
         "Formulasi Matematis &\nContoh Perhitungan Numerik\nAmbang Adaptif Histeresis\nAsimetris Sekuensial",
         size=27.5, color=OBSIDIAN, bold=True, ls=1.03)

    rect(s, 0.78, 3.64, 1.45, 0.05, fill=CRIMSON)
    rect(s, 0.78, 3.84, 7.55, 1.12, fill=WHITE, line=BORDER, radius=0.05)
    rect(s, 0.78, 3.84, 0.06, 1.12, fill=CRIMSON)
    text(s, 0.98, 3.94, 7.20, 0.92,
         "Panduan langkah demi langkah dari data mentah probe (/ping) dan statistik router → "
         "skor bukti LLR → CUSUM dua arah → INTI NOVELTY penurunan ambang adaptif berbasis "
         "komitmen per-koneksi & headroom → aksi rasio PCC sadar-SRLG (kalibrasi aktual Starlink A).",
         size=10.1, color=SLATE, ls=1.22)

    rect(s, 0.78, 5.20, 7.55, 0.015, fill=BORDER)
    text(s, 0.78, 5.38, 3.65, 0.22, "PENYUSUN", size=7.8, color=CRIMSON, bold=True, spacing=120)
    text(s, 0.78, 5.62, 3.65, 0.28, "Kasmil Papalia", size=13.0, color=OBSIDIAN, bold=True)
    text(s, 0.78, 5.92, 3.65, 0.24, "NIM D082252011", size=9.6, color=SLATE, font=MONO)

    text(s, 4.55, 5.38, 3.85, 0.22, "PEMBIMBING I", size=7.8, color=CRIMSON, bold=True, spacing=120)
    text(s, 4.55, 5.62, 3.85, 0.30, "Dr. Eng. Ady Wahyudi Paundu, S.T., M.T.", size=11.2, color=OBSIDIAN, bold=True)
    text(s, 4.55, 5.92, 3.85, 0.24, "Departemen Teknik Informatika · Unhas", size=9.2, color=SLATE)

    text(s, 0.78, 6.66, 7.60, 0.34,
         "Program Studi Magister Teknik Informatika · Fakultas Teknik · Universitas Hasanuddin · Gowa, 2026",
         size=8.6, color=MUTED)

    if os.path.exists(logo_p):
        rect(s, 10.34, 0.78, 1.48, 1.72, fill=WHITE, radius=0.10)
        s.shapes.add_picture(logo_p, Inches(10.50), Inches(0.90), height=Inches(1.48))

    text(s, 9.20, 2.86, 3.72, 0.24, "ALUR PENJELASAN RUMUS", size=8.4, color=GOLD_LIGHT, bold=True, spacing=140)
    rect(s, 9.20, 3.16, 3.60, 0.015, fill="4A3B3D")
    agenda = [
        ("01", "Peta 6 Rumus & Letak Novelty"),
        ("02", "Data Mentah Probe & Binerisasi"),
        ("03", "Model Observasi & Bobot LLR"),
        ("04", "Akumulasi CUSUM Dua Arah"),
        ("05", "INTI NOVELTY: Biaya & Ambang Adaptif"),
        ("06", "Simulasi 12 Siklus (Normal vs Sibuk)"),
        ("07", "Peta Aksi SRLG & Minimal-Remap PCC"),
    ]
    yy = 3.36
    for no, lbl in agenda:
        text(s, 9.20, yy, 0.40, 0.30, no, size=9.5, color=GOLD_LIGHT, bold=True, font=MONO)
        text(s, 9.64, yy, 3.30, 0.30, lbl, size=9.5, color=WHITE, bold=("NOVELTY" in lbl))
        yy += 0.44


# ---------------------------------------------------------------------------
# Slide 02 — Peta Besar 6 Rumus & Letak Novelty
# ---------------------------------------------------------------------------
def slide_02_roadmap(prs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    chrome(s, "Arsitektur Matematis", "Peta Besar 6 Rumus dalam Dua Skala Waktu",
           "Memisahkan dengan tegas fondasi deteksi yang diadopsi (Loop Cepat) dari NOVELTY penurunan ambang adaptif (Loop Lambat).", 2)

    # Blok Loop Cepat (atas)
    rect(s, MX, 1.50, SW - 2 * MX, 2.38, fill=WHITE, line=BORDER, radius=0.04)
    rect(s, MX, 1.50, SW - 2 * MX, 0.36, fill=STEEL)
    text(s, MX + 0.16, 1.57, 8.5, 0.24, "LOOP CEPAT — SETIAP SIKLUS PROBE (Δt = 6 DETIK) · OPERASI RINGAN (PENJUMLAHAN & PERBANDINGAN)",
         size=8.6, color=WHITE, bold=True, spacing=60)
    badge(s, SW - MX - 1.95, 1.55, 1.82, 0.25, "FONDASI + AKTUATOR", fill=STEEL_PALE, fg=STEEL, size=7.6)

    steps_fast = [
        ("RUMUS 1", "Binerisasi Probe", "RTT & loss 2 target\n→ pola y_k ∈ {00,10,01,11}", "Abaikan gangguan\n1 target saja", STEEL, STEEL_PALE),
        ("RUMUS 2", "Skor Bukti LLR", "ℓ(11) = +3,633 nat\nℓ(lain) = −0,288 nat", "Asimetri informasi\nbawaan (12,6×)", STEEL, STEEL_PALE),
        ("RUMUS 3", "CUSUM Dua Arah", "S↓ = max(0, S↓ + ℓ)\nS↑ = max(0, S↑ − ℓ)", "Akumulasi bukti\ndegradasi vs pulih", STEEL, STEEL_PALE),
        ("RUMUS 6", "Peta SRLG & PCC", "S↓ ≥ h↓* atau S↑ ≥ h↑*\n→ remap minimal", "Starlink → FO;\nhanya 1 bucket ubah", EMERALD, EMERALD_PALE),
    ]
    bw = 2.74
    gap = 0.36
    for idx, (tag, judul, isi, note, col, pale) in enumerate(steps_fast):
        bx = MX + 0.18 + idx * (bw + gap)
        by = 2.00
        rect(s, bx, by, bw, 1.72, fill=pale, line=col, radius=0.05, line_w=1.0)
        badge(s, bx + 0.12, by + 0.10, 0.96, 0.23, tag, fill=col, fg=WHITE, size=7.6)
        text(s, bx + 0.12, by + 0.38, bw - 0.24, 0.26, judul, size=10.6, color=OBSIDIAN, bold=True)
        text(s, bx + 0.12, by + 0.68, bw - 0.24, 0.50, isi, size=8.6, color=OBSIDIAN, font=MONO, ls=1.18)
        text(s, bx + 0.12, by + 1.24, bw - 0.24, 0.40, note, size=8.2, color=col, italic=True, ls=1.10)
        if idx < 3:
            text(s, bx + bw + 0.04, by + 0.68, 0.28, 0.34, "→", size=18, color=col, bold=True, align=PP_ALIGN.CENTER)

    # Panah umpan balik dari Loop Lambat ke Rumus 3/6
    text(s, 7.65, 3.92, 4.90, 0.28, "▲  Memasok ambang dinamis (h↓*, h↑*) ke komparator Loop Cepat  ▲",
         size=8.6, color=CRIMSON, bold=True, align=PP_ALIGN.CENTER)

    # Blok Loop Lambat (bawah — INTI NOVELTY)
    rect(s, MX, 4.24, SW - 2 * MX, 2.66, fill=CRIMSON_PALE, line=CRIMSON, radius=0.04, line_w=1.5)
    rect(s, MX, 4.24, SW - 2 * MX, 0.38, fill=CRIMSON)
    text(s, MX + 0.16, 4.32, 8.6, 0.24, "LOOP LAMBAT — SETIAP 2 MENIT · INTI NOVELTY PENELITIAN (AMBANG ADAPTIF BERBASIS KONDISI OPERASIONAL)",
         size=8.6, color=WHITE, bold=True, spacing=60)
    badge(s, SW - MX - 1.95, 4.30, 1.82, 0.25, "★ KONTRIBUSI UTAMA", fill=GOLD, fg=WHITE, size=7.6)

    slow_cards = [
        ("INPUT ROUTER", "Telemetri Operasional",
         "• Beban total B(t) vs kapasitas C_sehat\n• Stok koneksi K & laju baru λ\n• Umur koneksi L = K/λ (Hukum Little)\n• Riwayat durasi G & laju episode ν",
         OBSIDIAN, WHITE),
        ("RUMUS 4 (NOVELTY)", "Headroom & Kelangkaan",
         "• H(t) = max(0, (C_sehat − B(t))/C_sehat)\n• β(H) = β₀ / (H + ε_H)\n• Headroom longgar → β kecil\n• Headroom sempit → β melonjak",
         CRIMSON, WHITE),
        ("RUMUS 5 (NOVELTY)", "Ambang Asimetris Adaptif",
         "• h↓*(i) = ln(C_salah↓ · D↓ / (ν↓ Δt C_tunda↓))\n• h↑*(i) = ln(C_salah↑ · D↑ / (ν↑ Δt C_tunda↑))\n• β(H) di pembilang h↓* & penyebut h↑*\n• Asimetri otomatis menyusut saat sibuk!",
         CRIMSON, WHITE),
    ]
    sw_c = 3.74
    sgap = 0.26
    for idx, (tag, judul, isi, col, bgc) in enumerate(slow_cards):
        cx = MX + 0.18 + idx * (sw_c + sgap)
        cy = 4.76
        rect(s, cx, cy, sw_c, 1.98, fill=bgc, line=col, radius=0.05, line_w=1.0)
        badge(s, cx + 0.14, cy + 0.12, 1.55, 0.23, tag, fill=col, fg=WHITE, size=7.6)
        text(s, cx + 0.14, cy + 0.40, sw_c - 0.28, 0.26, judul, size=10.8, color=OBSIDIAN, bold=True)
        text(s, cx + 0.14, cy + 0.72, sw_c - 0.28, 1.18, isi, size=8.6, color=SLATE, ls=1.28)
        if idx < 2:
            text(s, cx + sw_c + 0.01, cy + 0.80, 0.24, 0.34, "→", size=16, color=CRIMSON, bold=True, align=PP_ALIGN.CENTER)


# ---------------------------------------------------------------------------
# Slide 03 — Langkah 1: Data Mentah Probe & Binerisasi (Rumus 1)
# ---------------------------------------------------------------------------
def slide_03_raw_data(prs, eqs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    chrome(s, "Langkah 1 · Data Mentah", "Dari Hasil /ping Mentah ke Pola Pengamatan Multi-Target",
           "Router mengirim 1 paket /ping tiap Δt = 6 detik ke M = 2 target publik (1.1.1.1 dan 8.8.8.8) per antarmuka WAN.", 3)

    # Atas: Rumus 1 + aturan ambang RTT
    eq_box(s, eqs["eq1_bin"], MX, 1.46, 7.65, 1.02, bg=WHITE, line=STEEL, accent=STEEL,
           label="PERSAMAAN (1) — BINERISASI SAMPEL PER TARGET (PACKET LOSS & RTT)", label_color=STEEL)

    rect(s, MX + 7.85, 1.46, SW - 2 * MX - 7.85, 1.02, fill=STEEL_PALE, line=STEEL, radius=0.04)
    text(s, MX + 8.02, 1.54, 4.0, 0.22, "ACUAN MEDIAN BERGULIR (W = 900 DETIK)", size=7.8, color=STEEL, bold=True, spacing=60)
    text(s, MX + 8.02, 1.80, 4.0, 0.60,
         "• Target 1 (1.1.1.1): med = 45 ms → buruk bila > 75 ms / LOSS\n"
         "• Target 2 (8.8.8.8): med = 58 ms → buruk bila > 88 ms / LOSS",
         size=8.6, color=OBSIDIAN, ls=1.25)

    # Tabel Data Mentah 12 Siklus
    headers = ["k", "Waktu", "RTT T1 (1.1.1.1)", "RTT T2 (8.8.8.8)", "Bit (b1, b2)", "Pola y_k", "Interpretasi Kejadian di Lapangan"]
    col_w = [0.46, 0.72, 1.52, 1.52, 1.15, 0.90, 5.82]
    rows = []
    med1, med2 = 45.0, 58.0
    for k, r1, lo1, r2, lo2, note in SAMPLES_12:
        b1 = 1 if (lo1 or (r1 is not None and r1 - med1 > 30)) else 0
        b2 = 1 if (lo2 or (r2 is not None and r2 - med2 > 30)) else 0
        t1s = "LOSS (hilang)" if lo1 else f"{r1} ms"
        t2s = "LOSS (hilang)" if lo2 else f"{r2} ms"
        rows.append([str(k), f"00:{k*6:02d}" if k*6 < 60 else f"01:{k*6-60:02d}",
                     t1s, t2s, f"({b1}, {b2})", f"{b1}{b2}", note])

    hi = {
        1: (GOLD_PALE, GOLD),         # k=2: 10
        3: (CRIMSON_PALE, CRIMSON),   # k=4: 11
        4: (CRIMSON_PALE, CRIMSON),   # k=5: 11
        5: (CRIMSON_PALE, CRIMSON),   # k=6: 11
        6: (GOLD_PALE, GOLD),         # k=7: pulih semu
        7: (GOLD_PALE, GOLD),         # k=8: pulih semu
        8: (CRIMSON_PALE, CRIMSON),   # k=9: kambuh
        9: (EMERALD_PALE, EMERALD),   # k=10: pulih sungguhan
    }
    clean_table(s, MX, 2.62, SW - 2 * MX, col_w, headers, rows,
                row_h=0.30, sz=8.2, hi_rows=hi, mono_cols={0, 1, 2, 3, 4, 5},
                aligns={0: PP_ALIGN.CENTER, 1: PP_ALIGN.CENTER, 4: PP_ALIGN.CENTER, 5: PP_ALIGN.CENTER})

    # Footer insight strip
    rect(s, MX, 6.62, SW - 2 * MX, 0.36, fill=OBSIDIAN, radius=0.04)
    text(s, MX + 0.16, 6.68, SW - 2 * MX - 0.32, 0.24,
         "Kunci desain multi-target: pola '10' pada k=2 menunjukkan masalah sisi target 1.1.1.1 — hanya pola '11' (k=4,5,6,9) yang diperlakukan sebagai bukti kuat degradasi jalur!",
         size=8.6, color=GOLD_LIGHT, bold=True)


# ---------------------------------------------------------------------------
# Slide 04 — Langkah 2: Model Observasi & Skor Bukti LLR (Rumus 2)
# ---------------------------------------------------------------------------
def slide_04_llr(prs, eqs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    chrome(s, "Langkah 2 · Bobot Bukti", "Mengubah Pola Biner Menjadi Log-Likelihood Ratio (LLR)",
           "Setiap pola pengamatan tidak dihitung sama rata, melainkan ditimbang seberapa kuat ia membedakan kondisi rusak (q₁) dari normal (q₀).", 4)

    # Kiri: Rumus 2 + substitusinya untuk Starlink A
    eq_box(s, eqs["eq2_q1"], MX, 1.48, 5.45, 0.86, bg=WHITE, line=BORDER, accent=STEEL,
           label="PERSAMAAN (2) — MODEL CAMPURAN TERDEGRADASI (p₁ = 0,25)", label_color=STEEL)
    eq_box(s, eqs["eq2_llr"], MX, 2.46, 5.45, 1.42, bg=WHITE, line=CRIMSON, accent=CRIMSON,
           label="PERSAMAAN (3) — LLR DUA NILAI (RINGAN DI LOOP CEPAT)", label_color=CRIMSON)

    # Kartu hitungan konkret Starlink A
    rect(s, MX, 4.02, 5.45, 2.86, fill=CRIMSON_PALE, line=CRIMSON, radius=0.05)
    badge(s, MX + 0.16, 4.14, 3.05, 0.25, "HITUNGAN NYATA: STARLINK A (TABEL 5)", fill=CRIMSON, fg=WHITE, size=7.8)
    text(s, MX + 0.16, 4.48, 5.15, 2.28,
         "Dari 19 sesi (~106 jam), peluang normal kedua target buruk:\n"
         "  q₀(11) = 0,00674   (sangat jarang: 0,67%)\n\n"
         "1) Jika y_k = 11 (kedua target buruk):\n"
         "   ℓ(11) = ln(0,75 + 0,25 / 0,00674) = ln(37,84) = +3,633 nat\n\n"
         "2) Jika y_k ∈ {00, 10, 01} (normal / 1 target saja):\n"
         "   ℓ(lainnya) = ln(1 − 0,25) = ln(0,75) = −0,288 nat",
         size=8.7, color=OBSIDIAN, font=MONO, ls=1.22)

    # Kanan: Chart LLR + Tabel 5 & 6 Ringkas
    picture_fit(s, eqs["chart_llr"], MX + 5.65, 1.48, 6.44, 2.95, framed=True, bg=WHITE, line=BORDER)

    # Tabel ringkas 3 jalur (Tabel 5 & 6 proposal)
    text(s, MX + 5.65, 4.54, 6.44, 0.22, "KALIBRASI NYATA 3 JALUR WAN (PROPOSAL TABEL 5 & 6, h = 12, Δt = 6 s)",
         size=8.0, color=STEEL, bold=True, spacing=60)
    headers = ["Jalur WAN", "q₀(11)", "ℓ(11)", "ℓ(lain)", "D↓", "D↑", "Tunda Evak / Pulih"]
    col_w = [1.28, 0.86, 0.72, 0.78, 0.62, 0.62, 1.56]
    rows = [
        ["Starlink A", "0,00674", "+3,63", "−0,288", "0,71", "0,26", "≈ 101 s / 276 s"],
        ["Starlink B", "0,00606", "+3,74", "−0,288", "0,74", "0,26", "≈ 98 s / 273 s"],
        ["Fiber Optic", "0,00005", "+8,48", "−0,288", "1,90", "0,29", "≈ 38 s / 251 s"],
    ]
    clean_table(s, MX + 5.65, 4.80, 6.44, col_w, headers, rows,
                row_h=0.35, sz=8.2, hi_rows={0: (CRIMSON_PALE, CRIMSON)},
                mono_cols={1, 2, 3, 4, 5, 6}, aligns={1: PP_ALIGN.RIGHT, 2: PP_ALIGN.RIGHT, 3: PP_ALIGN.RIGHT, 4: PP_ALIGN.RIGHT, 5: PP_ALIGN.RIGHT})

    rect(s, MX + 5.65, 6.26, 6.44, 0.62, fill=STEEL_PALE, line=STEEL, radius=0.04)
    text(s, MX + 5.80, 6.33, 6.14, 0.48,
         "Makna: FO sangat jarang rusak (q₀(11)=0,00005), maka 1 pola '11' pada FO bernilai +8,48 nat (2,3× lebih kuat dari Starlink) — sistem otomatis lebih cepat mendeteksi gangguan FO!",
         size=8.4, color=OBSIDIAN, ls=1.18)


# ---------------------------------------------------------------------------
# Slide 05 — Langkah 3: Akumulasi CUSUM Dua Arah (Rumus 3)
# ---------------------------------------------------------------------------
def slide_05_cusum(prs, eqs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    chrome(s, "Langkah 3 · Deteksi Sekuensial", "Akumulasi Bukti dengan CUSUM Dua Arah (Page / Lorden)",
           "Mengakumulasi skor LLR dari waktu ke waktu dengan lantai nol agar bukti lama tidak menumpuk tanpa batas.", 5)

    eq_box(s, eqs["eq3_cusum"], MX, 1.48, 7.60, 1.12, bg=WHITE, line=STEEL, accent=STEEL,
           label="PERSAMAAN (4) — PEMBARUAN STATISTIK CUSUM DUA ARAH PER SIKLUS k", label_color=STEEL)
    eq_box(s, eqs["eq3_tau"], MX + 7.80, 1.48, SW - 2 * MX - 7.80, 1.12, bg=STEEL_PALE, line=STEEL,
           label="PERSAMAAN (5) — TUNDA LORDEN", label_color=STEEL)

    # Dua kartu mekanisme transisi (Evakuasi vs Pemulihan)
    cw = (SW - 2 * MX - 0.30) / 2.0
    # Kiri: Arah Evakuasi
    rect(s, MX, 2.78, cw, 2.28, fill=WHITE, line=CRIMSON, radius=0.05, line_w=1.1)
    rect(s, MX, 2.78, cw, 0.36, fill=CRIMSON)
    text(s, MX + 0.16, 2.85, cw - 0.32, 0.24, "ARAH 1: DETEKSI DEGRADASI (SAAT STATUS = SEHAT)", size=8.6, color=WHITE, bold=True)
    bullets(s, MX + 0.18, 3.26, cw - 0.36, 1.66, [
        "Setiap pola buruk '11' menaikkan S↓ sebesar +3,633 nat.",
        "Setiap pola normal '00'/'10'/'01' menurunkan S↓ sebesar −0,288 nat (dibatasi lantai 0).",
        "Jika S↓ ≥ h↓*, status berubah SEHAT → DIEVAKUASI.",
        "Segera setelah transisi, kedua statistik (S↓, S↑) direset ke 0.",
    ], size=9.2, color=OBSIDIAN, ls=1.22, sa=5.0)

    # Kanan: Arah Pemulihan
    rx = MX + cw + 0.30
    rect(s, rx, 2.78, cw, 2.28, fill=WHITE, line=EMERALD, radius=0.05, line_w=1.1)
    rect(s, rx, 2.78, cw, 0.36, fill=EMERALD)
    text(s, rx + 0.16, 2.85, cw - 0.32, 0.24, "ARAH 2: DETEKSI PEMULIHAN (SAAT STATUS = DIEVAKUASI)", size=8.6, color=WHITE, bold=True)
    bullets(s, rx + 0.18, 3.26, cw - 0.36, 1.66, [
        "Tanda LLR dibalik (−ℓ(y)): setiap pola normal menaikkan S↑ sebesar +0,288 nat.",
        "Satu saja pola buruk '11' langsung menghukum S↑ sebesar −3,633 nat (sering langsung jatuh ke 0!).",
        "Jika S↑ ≥ h↑*, status kembali DIEVAKUASI → SEHAT, lalu reset S↓, S↑.",
        "Di antara keduanya (S↓ < h↓* dan S↑ < h↑*), status dipertahankan (zona penyangga).",
    ], size=9.2, color=OBSIDIAN, ls=1.22, sa=5.0)

    # Bawah: Perbandingan Kenapa Lebih Unggul dari k-berturut & Masalah yang Tersisa
    rect(s, MX, 5.26, 6.25, 1.62, fill=MIST, line=BORDER, radius=0.05)
    text(s, MX + 0.18, 5.36, 5.90, 0.24, "MENGAPA UNGGUL DARI ATURAN k-SAMPEL-BERTURUT?", size=8.4, color=OBSIDIAN, bold=True, spacing=60)
    bullets(s, MX + 0.18, 5.66, 5.90, 1.12, [
        "k-berturut menghitung jumlah kejadian tanpa bobot; 2 sampel baik sesaat langsung memicu pulih semu.",
        "CUSUM mengingat jejak bukti & menghukum keras kekambuhan '11' (−3,63 vs +0,29).",
    ], size=8.9, color=SLATE, ls=1.22, sa=4.0)

    rect(s, MX + 6.48, 5.26, SW - 2 * MX - 6.48, 1.62, fill=CRIMSON_PALE, line=CRIMSON, radius=0.05, line_w=1.2)
    badge(s, MX + 6.64, 5.36, 2.35, 0.24, "PERTANYAAN KUNCI → NOVELTY", fill=CRIMSON, fg=WHITE, size=7.6)
    text(s, MX + 6.64, 5.68, SW - 2 * MX - 6.80, 1.12,
         "CUSUM klasik tidak memberi tahu berapa nilai h↓ dan h↑ yang seharusnya dipakai!\n"
         "Berapa kali lebih ketat h↑ dibanding h↓? Di slide berikutnya, keduanya diturunkan secara analitis — bukan ditebak.",
         size=9.2, color=OBSIDIAN, bold=True, ls=1.22)


# ---------------------------------------------------------------------------
# Slide 06 — INTI NOVELTY (Bagian 1): Komitmen Per-Koneksi & Fungsi Biaya
# ---------------------------------------------------------------------------
def slide_06_cost_model(prs, eqs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    chrome(s, "Inti Novelty · Bagian 1", "Komitmen Per-Koneksi: Mengapa Biaya Kedua Arah Tidak Simetris",
           "Karena NAT menambatkan setiap koneksi baru sampai selesai, kesalahan evakuasi dan kesalahan pemulihan berdampak sangat berbeda.", 6)

    # Kiri atas: Matriks 4 Konsekuensi Keputusan
    headers = ["Arah Transisi", "Jika Terlalu Cepat (C_salah)", "Jika Terlalu Lambat (C_tunda / siklus)", "Satuan"]
    col_w = [1.65, 3.95, 4.10, 2.39]
    rows = [
        ["EVAKUASI\n(SEHAT → EVAK)",
         "Evakuasi palsu: kapasitas jalur sehat c_i menganggur selama τ_fp.\n→ C_salah↓ = β(H) · c_i · τ_fp  (kecil saat headroom longgar)",
         "Tunda evakuasi: λ·w_i·Δt koneksi baru/siklus masuk jalur buruk selama E[min(L,G)].\n→ C_tunda↓ = λ · w_i · Δt · E[min(L, G)]",
         "Kapasitas-detik vs\nKoneksi-detik"],
        ["PEMULIHAN\n(EVAK → SEHAT)",
         "Pemulihan palsu: koneksi baru selama τ_ev tertambat di jalur yang belum pulih!\n→ C_salah↑ = λ · w_i · τ_ev · E[min(L, G)]  (MAHAL!)",
         "Tunda pemulihan: kapasitas jalur sehat c_i tertahan 1 siklus Δt.\n→ C_tunda↑ = β(H) · c_i · Δt",
         "Koneksi-detik vs\nKapasitas-detik"],
    ]
    clean_table(s, MX, 1.46, SW - 2 * MX, col_w, headers, rows,
                hdr_fill=OBSIDIAN, row_h=0.92, sz=8.3,
                hi_rows={0: (CRIMSON_PALE, OBSIDIAN), 1: (EMERALD_PALE, OBSIDIAN)})

    # Bawah kiri: Rumus dasar h* (minimisasi biaya harapan)
    eq_box(s, eqs["eq4_base"], MX, 3.74, 4.55, 1.42, bg=CRIMSON_PALE, line=CRIMSON, accent=CRIMSON,
           label="PERSAMAAN (6) — AMBANG OPTIMUM ORDE-PERTAMA", label_color=CRIMSON)

    rect(s, MX, 5.30, 4.55, 1.56, fill=WHITE, line=BORDER, radius=0.05)
    text(s, MX + 0.16, 5.40, 4.25, 0.22, "ASAL RUMUS (MINIMISASI BIAYA HARAPAN)", size=7.8, color=CRIMSON, bold=True, spacing=60)
    text(s, MX + 0.16, 5.66, 4.25, 1.12,
         "Total biaya/detik ≈ C_salah·(e⁻ʰ/Δt) + ν·(h/D)·C_tunda.\n"
         "Turunkan terhadap h lalu samakan dengan 0 → diperoleh h*.\n"
         "Satuan bukan uang: skala absolut saling membatalkan di dalam ln(·)!",
         size=8.6, color=SLATE, ls=1.24)

    # Bawah kanan: Contoh hitungan data mentah Loop Lambat (Hukum Little)
    rx = MX + 4.78
    rw = SW - 2 * MX - 4.78
    eq_box(s, eqs["eq4_little"], rx, 3.74, rw, 1.00, bg=WHITE, line=STEEL, accent=STEEL,
           label="CONTOH DATA ROUTER → KOMITMEN PER-KONEKSI (HUKUM LITTLE)", label_color=STEEL)

    rect(s, rx, 4.88, rw, 1.98, fill=WHITE, line=BORDER, radius=0.05)
    text(s, rx + 0.18, 4.98, rw - 0.36, 0.24, "HASIL KONSEKUENSI KONEKSI STARLINK A (K=900, λ=15 kon/s, w=1/3, Δt=6 s, G=120 s)",
         size=7.9, color=OBSIDIAN, bold=True, spacing=40)
    bullets(s, rx + 0.18, 5.28, rw - 0.36, 1.48, [
        "Koneksi baru ke Starlink A per siklus: λ · w_i · Δt = 15 × (1/3) × 6 = 30 koneksi/siklus.",
        "Biaya tunda evakuasi (C_tunda↓) = 30 koneksi × 40 detik = 1.200 koneksi-detik/siklus.",
        "Biaya pemulihan palsu (C_salah↑, τ_ev = 60 s) = 15 × (1/3) × 60 × 40 = 12.000 koneksi-detik.",
        "Perhatikan: 1 kali pemulihan palsu (12.000) bernilai 10× lebih mahal daripada 1 siklus tunda evakuasi!",
    ], size=8.7, color=SLATE, ls=1.20, sa=4.0)


# ---------------------------------------------------------------------------
# Slide 07 — INTI NOVELTY (Bagian 2): Rumus Ambang Adaptif & Perbandingan 2 Kondisi
# ---------------------------------------------------------------------------
def slide_07_adaptive_thresholds(prs, eqs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    chrome(s, "Inti Novelty · Bagian 2", "Perumusan Ambang Adaptif: Jam Normal vs Jam Sibuk",
           "Posisi β(H) yang berlawanan (pembilang pada h↓*, penyebut pada h↑*) membuat asimetri mengecil otomatis saat kapasitas menipis.", 7)

    # Kiri (6.45 in): 3 Rumus + Tabel Substitusi Numerik
    lw = 6.50
    eq_box(s, eqs["eq5_headroom"], MX, 1.44, lw, 0.86, bg=WHITE, line=OBSIDIAN, accent=OBSIDIAN,
           label="PERSAMAAN (7) — HEADROOM H(t) & BOBOT KELANGKAAN β(H)", label_color=OBSIDIAN)
    eq_box(s, eqs["eq5_hdown"], MX, 2.38, lw, 1.00, bg=CRIMSON_PALE, line=CRIMSON, accent=CRIMSON,
           label="PERSAMAAN (8) — AMBANG EVAKUASI (β(H) DI PEMBILANG → H↓ MAKA h↓* NAIK)", label_color=CRIMSON)
    eq_box(s, eqs["eq5_hup"], MX, 3.46, lw, 1.00, bg=EMERALD_PALE, line=EMERALD, accent=EMERALD,
           label="PERSAMAAN (9) — AMBANG PEMULIHAN (β(H) DI PENYEBUT → H↓ MAKA h↑* TURUN)", label_color=EMERALD)

    # Tabel perbandingan 2 kondisi operasional
    text(s, MX, 4.58, lw, 0.22, "HASIL SUBSTITUSI NUMERIK STARLINK A (C_sehat = 200 Mbps, c_i = 100 Mbps, β₀ = 0,05)",
         size=7.9, color=CRIMSON, bold=True, spacing=40)
    headers = ["Kondisi Operasional", "B(t)", "H(t)", "β(H)", "h↓* (Evak)", "h↑* (Pulih)", "Rasio h↑/h↓"]
    col_w = [1.62, 0.68, 0.56, 0.72, 1.06, 1.08, 0.78]
    rows = [
        ["A: Jam Normal\n(Longgar)", "50\nMbps", "75%", "0,0625", "5,99\n(2×11=12s)", "10,82\n(38×=228s)", "1,81×"],
        ["B: Jam Sibuk\n(Sempit)", "180\nMbps", "10%", "0,3333", "7,67\n(3×11=18s)", "9,15\n(32×=192s)", "1,19×"],
    ]
    clean_table(s, MX, 4.84, lw, col_w, headers, rows,
                row_h=0.58, sz=8.2,
                hi_rows={0: (STEEL_PALE, STEEL), 1: (GOLD_PALE, GOLD)},
                mono_cols={1, 2, 3, 4, 5, 6},
                aligns={1: PP_ALIGN.CENTER, 2: PP_ALIGN.CENTER, 3: PP_ALIGN.CENTER, 4: PP_ALIGN.CENTER, 5: PP_ALIGN.CENTER, 6: PP_ALIGN.CENTER})

    # Ringkasan logika
    rect(s, MX, 6.40, lw, 0.54, fill=OBSIDIAN, radius=0.04)
    text(s, MX + 0.14, 6.46, lw - 0.28, 0.42,
         "Tanpa mengubah satu pun parameter manual, penurunan headroom 75% → 10% menaikkan β(H) sebesar 5,3×,\nmenaikkan h↓* (+1,68 nat) dan menurunkan h↑* (−1,67 nat) → asimetri menyusut dari 1,81× ke 1,19×!",
         size=8.2, color=GOLD_LIGHT, bold=True, ls=1.18)

    # Kanan: Kurva Matplotlib Ambang Adaptif terhadap Headroom
    rx = MX + lw + 0.22
    rw = SW - 2 * MX - lw - 0.22
    picture_fit(s, eqs["chart_headroom"], rx, 1.44, rw, 5.50, framed=True, bg=WHITE, line=BORDER)


# ---------------------------------------------------------------------------
# Slide 08 — Simulasi 12 Siklus Data Mentah: Kondisi A vs Kondisi B
# ---------------------------------------------------------------------------
def slide_08_simulation(prs, eqs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    chrome(s, "Simulasi Data Mentah", "Perbandingan Eksekusi 12 Siklus: Jam Normal vs Jam Sibuk",
           "Dengan masukan /ping yang identik persis, kedua kondisi menghasilkan respons berbeda secara otomatis sesuai ketersediaan headroom.", 8)

    # Kiri: Chart 12 siklus
    picture_fit(s, eqs["chart_simulasi"], MX, 1.46, 6.55, 5.44, framed=True, bg=WHITE, line=BORDER)

    # Kanan atas: Tabel jejak siklus penting
    rx = MX + 6.75
    rw = SW - 2 * MX - 6.75
    text(s, rx, 1.46, rw, 0.22, "JEJAK STATISTIK CUSUM & KEPUTUSAN (STARLINK A)", size=8.0, color=OBSIDIAN, bold=True, spacing=60)

    rA = simulate_cusum(HD_A, HU_A)
    rB = simulate_cusum(HD_B, HU_B)
    headers = ["k", "y_k", "ℓ(y)", "Kondisi A (h↓=5,99)", "Kondisi B (h↓=7,67)"]
    col_w = [0.40, 0.50, 0.68, 1.88, 1.88]
    trows = []
    for a, b in zip(rA, rB):
        k, yk, ll = a[0], a[1], a[2]
        def fmt_st(r):
            sd, su, st, ev = r[3], r[4], r[5], r[6]
            if ev == "EVAKUASI":
                return f"S↓={sd:.2f} → EVAK!"
            if st == "SEHAT":
                return f"S↓={sd:.2f} | SEHAT"
            return f"S↑={su:.2f} | EVAK"
        trows.append([str(k), yk, f"{ll:+.2f}", fmt_st(a), fmt_st(b)])

    hi = {
        1: (GOLD_PALE, GOLD),
        4: (CRIMSON_PALE, CRIMSON),
        5: (GOLD_PALE, GOLD),
        8: (CRIMSON_PALE, CRIMSON),
    }
    clean_table(s, rx, 1.72, rw, col_w, headers, trows,
                row_h=0.295, sz=7.7, hi_rows=hi, mono_cols={0, 1, 2, 3, 4},
                aligns={0: PP_ALIGN.CENTER, 1: PP_ALIGN.CENTER, 2: PP_ALIGN.RIGHT})

    # Kanan bawah: 3 Sorotan Klinis
    rect(s, rx, 5.66, rw, 1.24, fill=EMERALD_PALE, line=EMERALD, radius=0.05)
    text(s, rx + 0.14, 5.74, rw - 0.28, 0.22, "3 BUKTI KUNCI DARI SIMULASI DI ATAS:", size=8.0, color=EMERALD, bold=True, spacing=50)
    bullets(s, rx + 0.14, 5.98, rw - 0.28, 0.88, [
        "k=5 vs k=6: Jam normal langsung evakuasi (12 s); jam sibuk menahan 1 siklus (18 s) agar tidak gegabah membuang jalur.",
        "k=7–9: Pemulihan semu 2 siklus digagalkan (k=9 mereset S↑→0), sedangkan failover k=2 sudah tertipu!",
        "k≥10: Jam sibuk pulih di k=41 (6 siklus / 36 detik lebih cepat daripada jam normal di k=47).",
    ], size=7.9, color=OBSIDIAN, ls=1.15, sa=2.5)


# ---------------------------------------------------------------------------
# Slide 09 — Langkah Akhir: Peta Aksi SRLG & Kuantisasi PCC Minimal-Remap
# ---------------------------------------------------------------------------
def slide_09_srlg_pcc(prs, eqs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    chrome(s, "Langkah 4 · Aktuator PCC & Pembanding", "Peta Aksi Sadar-SRLG & Kuantisasi Hash Perubahan Minimal",
           "Begitu status Starlink A berubah menjadi DIEVAKUASI pada k=5, bobot diterjemahkan ke aturan PCC MikroTik dengan gangguan sesi seminimal mungkin.", 9)

    eq_box(s, eqs["eq6_remap"], MX, 1.46, SW - 2 * MX, 1.00, bg=WHITE, line=EMERALD, accent=EMERALD,
           label="PERSAMAAN (10) — KUANTISASI BOBOT KE N KELOMPOK HASH DENGAN PERUBAHAN PEMETAAN MINIMAL", label_color=EMERALD)

    # Visualisasi Sebelum vs Sesudah Evakuasi Starlink A (N=3)
    by = 2.66
    # Kartu Kiri: Sebelum Evakuasi (Normal 1:1:1)
    rect(s, MX, by, 4.30, 2.74, fill=WHITE, line=BORDER, radius=0.05)
    rect(s, MX, by, 4.30, 0.34, fill=OBSIDIAN)
    text(s, MX + 0.14, by + 0.06, 4.02, 0.22, "SEBELUM EVAKUASI (k = 1..4) · RASIO 1 : 1 : 1", size=8.2, color=WHITE, bold=True)

    buckets_before = [
        ("PCC 3/0", "Fiber Optic (FO)", "ether3-ISP-C", EMERALD, EMERALD_PALE),
        ("PCC 3/1", "Starlink A (SL-A)", "ether1-ISP-A", CRIMSON, CRIMSON_PALE),
        ("PCC 3/2", "Starlink B (SL-B)", "ether2-ISP-B", STEEL, STEEL_PALE),
    ]
    for i, (bk, gw, eth, col, pale) in enumerate(buckets_before):
        ry = by + 0.52 + i * 0.70
        rect(s, MX + 0.18, ry, 1.15, 0.52, fill=col, radius=0.08)
        text(s, MX + 0.18, ry + 0.12, 1.15, 0.28, bk, size=9.6, color=WHITE, bold=True, font=MONO, align=PP_ALIGN.CENTER)
        text(s, MX + 1.38, ry + 0.10, 0.32, 0.30, "→", size=14, color=col, bold=True, align=PP_ALIGN.CENTER)
        rect(s, MX + 1.74, ry, 2.38, 0.52, fill=pale, line=col, radius=0.06)
        text(s, MX + 1.86, ry + 0.06, 2.15, 0.22, gw, size=9.2, color=OBSIDIAN, bold=True)
        text(s, MX + 1.86, ry + 0.28, 2.15, 0.18, eth, size=7.8, color=SLATE, font=MONO)

    # Tengah: Kotak Peta Aksi SRLG
    mx_c = MX + 4.48
    rect(s, mx_c, by, 3.12, 2.74, fill=GOLD_PALE, line=GOLD, radius=0.05, line_w=1.2)
    badge(s, mx_c + 0.18, by + 0.14, 2.76, 0.26, "ATURAN PETA AKSI SADAR-SRLG", fill=GOLD, fg=WHITE, size=7.8)
    bullets(s, mx_c + 0.18, by + 0.52, 2.76, 2.10, [
        "SL-A & SL-B berbagi cuaca + konstelasi (SRLG, peluang bersama 0,64).",
        "Porsi SL-A yang dievakuasi dialihkan ke FO, BUKAN ke SL-B!",
        "Jika FO yang dievakuasi → dibagi proporsional ke SL-A & SL-B.",
        "Jika semua dievakuasi → tahan bobot nominal 1:1:1.",
    ], size=8.4, color=OBSIDIAN, ls=1.20, sa=4.0)

    # Kanan: Sesudah Evakuasi (FO 2/3, SL-B 1/3)
    rx = MX + 7.78
    rw = SW - 2 * MX - 7.78
    rect(s, rx, by, rw, 2.74, fill=WHITE, line=EMERALD, radius=0.05, line_w=1.2)
    rect(s, rx, by, rw, 0.34, fill=EMERALD)
    text(s, rx + 0.14, by + 0.06, rw - 0.28, 0.22, "SESUDAH EVAKUASI (k = 5) · RASIO FO 2/3, SL-B 1/3", size=8.0, color=WHITE, bold=True)

    buckets_after = [
        ("PCC 3/0", "Fiber Optic (FO)", "TIDAK BERUBAH (tetap)", EMERALD, EMERALD_PALE, False),
        ("PCC 3/1", "Fiber Optic (FO)  ★", "PINDAH: SL-A → FO (1 remap)", CRIMSON, CRIMSON_PALE, True),
        ("PCC 3/2", "Starlink B (SL-B)", "TIDAK BERUBAH (tetap)", STEEL, STEEL_PALE, False),
    ]
    for i, (bk, gw, st_txt, col, pale, changed) in enumerate(buckets_after):
        ry = by + 0.52 + i * 0.70
        rect(s, rx + 0.16, ry, 1.12, 0.52, fill=col, radius=0.08)
        text(s, rx + 0.16, ry + 0.12, 1.12, 0.28, bk, size=9.4, color=WHITE, bold=True, font=MONO, align=PP_ALIGN.CENTER)
        text(s, rx + 1.32, ry + 0.10, 0.30, 0.30, "→", size=14, color=col, bold=True, align=PP_ALIGN.CENTER)
        rect(s, rx + 1.66, ry, rw - 1.82, 0.52, fill=pale, line=col, radius=0.06, line_w=(1.4 if changed else 0.75))
        text(s, rx + 1.78, ry + 0.06, rw - 2.04, 0.22, gw, size=9.0, color=(CRIMSON if changed else OBSIDIAN), bold=True)
        text(s, rx + 1.78, ry + 0.28, rw - 2.04, 0.18, st_txt, size=7.7, color=(CRIMSON if changed else SLATE), bold=changed)

    # Bawah: Eksekusi Lintas Perangkat (RouterOS vs nftables)
    rect(s, MX, 5.58, SW - 2 * MX, 1.32, fill=WHITE, line=BORDER, radius=0.05)
    rect(s, MX, 5.58, 0.08, 1.32, fill=STEEL)
    text(s, MX + 0.24, 5.68, 11.5, 0.22, "EKSEKUSI LINTAS PERANGKAT & KEAMANAN SESI PELANGGAN", size=8.4, color=STEEL, bold=True, spacing=60)
    bullets(s, MX + 0.24, 5.96, 11.5, 0.86, [
        "Perubahan minimal (Σ 1{m_j ≠ m_j(t⁻)} = 1): hanya aturan mangle bucket 3/1 yang diubah via RouterOS API-SSL; bucket 3/0 & 3/2 tidak disentuh.",
        "Koneksi aktif tidak terputus: tabel NAT menambatkan sesi lama di jalurnya, sementara koneksi baru pada bucket 3/1 langsung masuk jalur sehat (FO).",
        "Tidak terikat satu merek: operasi matematis yang sama persis dapat dijalankan pada Linux nftables (jhash map) sebagai realisasi pembanding.",
    ], size=8.7, color=SLATE, ls=1.18, sa=3.0)


# ---------------------------------------------------------------------------
# Slide 10 — Ringkasan Eksekutif & Panduan Jawab Penguji
# ---------------------------------------------------------------------------
def slide_10_summary_qa(prs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    chrome(s, "Ringkasan & Pertahanan Seminar", "Naskah 30 Detik & Antisipasi Pertanyaan Matematis Penguji",
           "Rangkuman pesan kunci untuk menutup pemaparan rumus sekaligus jawaban ringkas terhadap 4 pertanyaan yang paling mungkin muncul.", 10)

    # Atas: Kartu Naskah 30 Detik (Dark Editorial highlight)
    rect(s, MX, 1.48, SW - 2 * MX, 1.44, fill=OBSIDIAN, radius=0.05)
    rect(s, MX, 1.48, 0.10, 1.44, fill=GOLD)
    badge(s, MX + 0.26, 1.60, 2.75, 0.25, "KALIMAT KUNCI PRESENTASI (30 DETIK)", fill=GOLD, fg=OBSIDIAN, size=7.7)
    text(s, MX + 0.26, 1.94, SW - 2 * MX - 0.52, 0.90,
         "\"Kebaruan kami bukan sekadar memakai CUSUM, melainkan menurunkan ambang evakuasi h↓* dan ambang pemulihan h↑* secara analitis "
         "dari komitmen per-koneksi dan headroom. Dengan kalibrasi Starlink A yang sama persis, saat headroom longgar 75% sistem mengevakuasi "
         "dalam 12 detik dan menunggu 228 detik sebelum pulih (asimetri 1,81×). Saat jam sibuk (headroom 10%), β(H) otomatis naik 5,3× sehingga "
         "asimetri menyusut sendiri ke 1,19× agar kapasitas sehat tidak tertahan percuma.\"",
         size=9.8, color=WHITE, italic=True, ls=1.24)

    # Bawah: Grid 2x2 Antisipasi Pertanyaan Matematis Penguji
    qa = [
        ("Q1 · MENGAPA ADA 'BIAYA' — APAKAH SATUANNYA RUPIAH?",
         "Bukan rupiah. Biaya dinyatakan dalam satuan operasional: koneksi-detik (paparan koneksi di jalur buruk) dan kapasitas-detik (kapasitas sehat yang tertahan). Karena ambang memakai rasio di dalam ln(·), skala absolut saling membatalkan.",
         CRIMSON, CRIMSON_PALE),
        ("Q2 · BUKANKAH β₀ TETAP PARAMETER YANG DITALA?",
         "β₀ hanya menjembatani konversi satuan sekali pada tahap Simulation Prototyping, lalu dikunci. Berbeda dari ambang statis yang harus ditala ulang tiap kondisi beban, β(H) = β₀/(H+ε_H) menggeser h↓* dan h↑* secara otomatis mengikuti headroom.",
         STEEL, STEEL_PALE),
        ("Q3 · MENGAPA RUMUS AMBANG MEMAKAI LOGARITMA (ln)?",
         "Pada teori Lorden, jarak rata-rata antar-alarm palsu (ARL) tumbuh eksponensial (≈ e^h), sedangkan tunda deteksi tumbuh linear (≈ h/D). Turunan fungsi biaya total terhadap h menghasilkan e^h = rasio biaya → h* = ln(rasio biaya).",
         EMERALD, EMERALD_PALE),
        ("Q4 · BAGAIMANA JIKA DATA PROBE TIDAK I.I.D. (ADA AUTOKORELASI)?",
         "Kami mengakui secara eksplisit (Batasan 1.7 & Subbab 2.5.3) bahwa pendekatan Lorden dipakai sebagai aproksimasi analitis orde-pertama untuk menurunkan bentuk ambang adaptif, sedangkan ARL dan E–U diverifikasi empiris lewat replay data nyata.",
         GOLD, GOLD_PALE),
    ]
    cw = (SW - 2 * MX - 0.28) / 2.0
    ch = 1.82
    for idx, (q, a, col, pale) in enumerate(qa):
        r, c = divmod(idx, 2)
        qx = MX + c * (cw + 0.28)
        qy = 3.12 + r * (ch + 0.20)
        rect(s, qx, qy, cw, ch, fill=WHITE, line=col, radius=0.05, line_w=1.0)
        rect(s, qx, qy, cw, 0.34, fill=pale)
        rect(s, qx, qy, 0.08, ch, fill=col)
        text(s, qx + 0.18, qy + 0.07, cw - 0.30, 0.22, q, size=8.4, color=col, bold=True)
        text(s, qx + 0.18, qy + 0.44, cw - 0.30, ch - 0.52, a, size=8.9, color=SLATE, ls=1.24)


def main():
    eqs = generate_all_assets()
    prs = Presentation()
    prs.slide_width = Inches(SW)
    prs.slide_height = Inches(SH)

    slide_01_cover(prs)
    slide_02_roadmap(prs)
    slide_03_raw_data(prs, eqs)
    slide_04_llr(prs, eqs)
    slide_05_cusum(prs, eqs)
    slide_06_cost_model(prs, eqs)
    slide_07_adaptive_thresholds(prs, eqs)
    slide_08_simulation(prs, eqs)
    slide_09_srlg_pcc(prs, eqs)
    slide_10_summary_qa(prs)

    prs.save(OUT)
    print(f"OK: {OUT} ({len(prs.slides)} slides)")


if __name__ == "__main__":
    main()
