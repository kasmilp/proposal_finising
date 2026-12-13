"""
Generate bespoke 300 DPI academic diagrams and charts for the brand-new 12-slide
Thesis Proposal Presentation (Latar Belakang & Permasalahan, Research Gap & Kebaruan,
Metodologi Penelitian, Rancangan Eksperimen & Pengujian, Target Hasil & Kontribusi).
All empirical values are sourced strictly from proposal_baru.docx.
"""
import os
import zipfile
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.patches import FancyBboxPatch, Polygon, Circle, FancyArrowPatch

OUT_DIR = r"c:\Users\kasmi\OneDrive\Dokumen\GitHub\proposal_finising\presentasi_ppt\assets_terbaru"
DOCX_PATH = r"c:\Users\kasmi\OneDrive\Dokumen\GitHub\proposal_finising\proposal_baru.docx"
os.makedirs(OUT_DIR, exist_ok=True)

# Unified Academic Color Palette
NAVY = "#0F2942"
BLUE = "#1D5FA7"
BLUE_LIGHT = "#DBEAFE"
BLUE_PALE = "#EFF6FF"
GREEN = "#15803D"
GREEN_LIGHT = "#DCFCE7"
RED = "#B91C1C"
RED_LIGHT = "#FEE2E2"
AMBER = "#D97706"
AMBER_LIGHT = "#FEF3C7"
SLATE = "#334155"
MUTED = "#64748B"
BORDER = "#CBD5E1"
BG_SOFT = "#F8FAFC"
WHITE = "#FFFFFF"

plt.rcParams["font.family"] = "sans-serif"
plt.rcParams["font.sans-serif"] = ["Arial", "DejaVu Sans"]
plt.rcParams["axes.edgecolor"] = "#94A3B8"
plt.rcParams["axes.linewidth"] = 0.8


def extract_unhas_logo():
    """Extract UNHAS logo (media/image2.png) from proposal_baru.docx."""
    dst = os.path.join(OUT_DIR, "logo_unhas.png")
    try:
        with zipfile.ZipFile(DOCX_PATH, "r") as z:
            if "word/media/image2.png" in z.namelist():
                with open(dst, "wb") as f:
                    f.write(z.read("word/media/image2.png"))
                print("Extracted logo_unhas.png")
    except Exception as e:
        print("Logo extract warning:", e)


def rbox(ax, x, y, w, h, fc=WHITE, ec=NAVY, lw=1.3, r=0.12, ls="-", zorder=3, alpha=1.0):
    p = FancyBboxPatch(
        (x, y), w, h,
        boxstyle=f"round,pad=0,rounding_size={r}",
        facecolor=fc, edgecolor=ec, linewidth=lw, linestyle=ls, zorder=zorder, alpha=alpha
    )
    ax.add_patch(p)
    return p


def arrow(ax, x1, y1, x2, y2, color=SLATE, lw=1.4, style="-|>", rad=0.0, ls="-", zorder=4):
    a = FancyArrowPatch(
        (x1, y1), (x2, y2),
        arrowstyle=style, mutation_scale=12,
        color=color, linewidth=lw, linestyle=ls,
        connectionstyle=f"arc3,rad={rad}", zorder=zorder
    )
    ax.add_patch(a)
    return a


# ==============================================================================
# 1. SLIDE 1 COVER VISUAL (Compact Clean Architecture Schematic)
# ==============================================================================
def make_s01_cover_visual():
    fig, ax = plt.subplots(figsize=(5.2, 5.2), dpi=300)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)
    ax.axis("off")
    fig.patch.set_facecolor(WHITE)

    # Subtle card backdrop
    rbox(ax, 0.25, 0.25, 9.5, 9.5, fc=BG_SOFT, ec=BORDER, lw=1.2, r=0.35, zorder=1)

    ax.text(5.0, 9.38, "Skema Konseptual Arsitektur Multi-WAN", ha="center", va="center",
            fontsize=11.5, fontweight="bold", color=NAVY)
    ax.text(5.0, 8.98, "Integrasi Kontroler Adaptif Eksternal & Aktuator PCC", ha="center", va="center",
            fontsize=8.4, color=MUTED)

    # Top: 3 WAN links (lowered slightly so SRLG bracket has wide clean margin below subtitle)
    wans = [
        (0.68, "WAN 1: Fiber Optic", "Latensi rendah\nDegradasi operasional", GREEN, GREEN_LIGHT),
        (3.72, "WAN 2: Starlink A", "LEO · Rain fade\n& transien 15 dtk", BLUE, BLUE_LIGHT),
        (6.76, "WAN 3: Starlink B", "LEO · Risiko bersama\n(SRLG dgn SL-A)", BLUE, BLUE_LIGHT),
    ]
    for wx, title, sub, ec, fc in wans:
        rbox(ax, wx, 6.68, 2.58, 1.42, fc=fc, ec=ec, lw=1.4, r=0.18)
        ax.text(wx + 1.29, 7.68, title, ha="center", va="center", fontsize=8.3, fontweight="bold", color=NAVY)
        ax.text(wx + 1.29, 7.08, sub, ha="center", va="center", fontsize=7.2, color=SLATE, linespacing=1.25)

    # SRLG bracket between Starlink A & B
    ax.plot([5.01, 5.01, 8.05, 8.05], [8.14, 8.32, 8.32, 8.14], color=AMBER, lw=1.4, ls="--", zorder=5)
    ax.text(6.53, 8.38, "SRLG (Cuaca / Atmosfer Bersama)", ha="center", va="bottom",
            fontsize=7.0, fontweight="bold", color=AMBER)

    # Middle-Left: Router MikroTik Actuator (narrower to widen center API gap!)
    rbox(ax, 0.68, 3.92, 3.85, 1.90, fc=WHITE, ec=NAVY, lw=1.6, r=0.20)
    ax.text(2.605, 5.40, "Router MikroTik RB1100AHx4", ha="center", va="center",
            fontsize=8.5, fontweight="bold", color=NAVY)
    ax.text(2.605, 4.92, "Aktuator PCC (N Kelompok Hash)", ha="center", va="center",
            fontsize=7.6, color=BLUE, fontweight="bold")
    ax.text(2.605, 4.35, "• Koneksi baru → pemetaan aktif\n• Koneksi lama → tetap (NAT)",
            ha="center", va="center", fontsize=7.0, color=SLATE, linespacing=1.3)

    # Middle-Right: External Controller (Novelty Core)
    rbox(ax, 5.48, 3.55, 3.86, 2.48, fc=BLUE_PALE, ec=BLUE, lw=1.8, r=0.22, ls="--")
    ax.text(7.41, 5.70, "Kontroler Eksternal (Inti Usulan)", ha="center", va="center",
            fontsize=8.3, fontweight="bold", color=NAVY)
    rbox(ax, 5.70, 4.74, 3.42, 0.72, fc=WHITE, ec=BLUE, lw=1.1, r=0.12)
    ax.text(7.41, 5.10, "Loop Cepat (±6 dtk): CUSUM 2 Arah\n+ Peta Aksi SRLG & Kuantisasi",
            ha="center", va="center", fontsize=6.9, color=NAVY, linespacing=1.22)
    rbox(ax, 5.70, 3.78, 3.42, 0.72, fc=AMBER_LIGHT, ec=AMBER, lw=1.2, r=0.12)
    ax.text(7.41, 4.14, "Loop Lambat (2 mnt): Headroom\n& Ambang Adaptif (h↓, h↑)",
            ha="center", va="center", fontsize=6.9, color=NAVY, fontweight="bold", linespacing=1.22)

    # Arrows WAN -> Router
    arrow(ax, 1.97, 6.68, 1.97, 5.85, color=GREEN, lw=1.5)
    arrow(ax, 5.01, 6.68, 2.95, 5.85, color=BLUE, lw=1.5)
    arrow(ax, 8.05, 6.68, 3.70, 5.85, color=BLUE, lw=1.5)

    # Bidirectional API-SSL Router <-> Controller in wide center gap (4.53..5.48)
    arrow(ax, 4.56, 5.20, 5.45, 5.20, color=BLUE, lw=1.5)
    arrow(ax, 5.45, 4.52, 4.56, 4.52, color=AMBER, lw=1.5)
    ax.text(5.005, 5.36, "Probe", ha="center", va="bottom", fontsize=6.9, color=BLUE, fontweight="bold")
    ax.text(5.005, 4.34, "API-SSL", ha="center", va="top", fontsize=6.9, color=AMBER, fontweight="bold")

    # Bottom: Clients / Evaluation
    rbox(ax, 0.68, 1.28, 3.85, 1.55, fc=GREEN_LIGHT, ec=GREEN, lw=1.4, r=0.18)
    ax.text(2.605, 2.42, "Pelanggan LAN (RT/RW Net)", ha="center", va="center",
            fontsize=8.4, fontweight="bold", color=NAVY)
    ax.text(2.605, 1.82, "Target: Paparan E ↓  |  Osilasi F ↓\nQoS (Delay, Jitter, Loss, Throughput) ↑",
            ha="center", va="center", fontsize=7.1, color=SLATE, linespacing=1.32)

    rbox(ax, 5.48, 1.28, 3.86, 1.55, fc=WHITE, ec=SLATE, lw=1.2, r=0.18)
    ax.text(7.41, 2.42, "Portabilitas Lintas Aktuator", ha="center", va="center",
            fontsize=8.2, fontweight="bold", color=NAVY)
    ax.text(7.41, 1.82, "Utama: PCC RouterOS MikroTik\nPembanding: Linux nftables (jhash)",
            ha="center", va="center", fontsize=7.1, color=SLATE, linespacing=1.32)

    arrow(ax, 2.605, 3.92, 2.605, 2.86, color=GREEN, lw=1.6)
    arrow(ax, 7.41, 3.55, 7.41, 2.86, color=SLATE, lw=1.3, ls="--")

    ax.text(5.0, 0.68, "Lokasi Studi: RT/RW Net Desa Waeura, Kab. Buru, Maluku (FO + 2 LEO)",
            ha="center", va="center", fontsize=7.4, color=MUTED, style="italic")

    plt.tight_layout(pad=0.1)
    plt.savefig(os.path.join(OUT_DIR, "fig_s01_cover.png"), dpi=300, facecolor=WHITE)
    plt.close(fig)


# ==============================================================================
# 2. SLIDE 2: TOPOLOGI MULTI-WAN & KEGAGALAN PCC STATIS
# ==============================================================================
def make_s02_topologi_pcc():
    fig, ax = plt.subplots(figsize=(8.0, 5.2), dpi=300)
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 8.0)
    ax.axis("off")
    fig.patch.set_facecolor(WHITE)

    # Top panel: Topology & Problem
    rbox(ax, 0.15, 4.05, 11.7, 3.80, fc=BG_SOFT, ec=BORDER, lw=1.1, r=0.22, zorder=1)
    ax.text(0.42, 7.56, "A. Kondisi Nyata Topologi Multi-WAN Heterogen & Karakteristik Gangguan",
            ha="left", va="center", fontsize=9.8, fontweight="bold", color=NAVY)

    # 3 ISPs on left
    isp_y = [6.35, 5.28, 4.22]
    isp_data = [
        ("WAN 1 · Fiber Optic (IndiHome)", "Maks. teramati 82 Mbps · 57% siklus buruk sesi 17–18 Nov", GREEN, GREEN_LIGHT),
        ("WAN 2 · LEO Starlink A", "Rain fade (137→90 Mbps) & transien siklus 15 detik", RED, RED_LIGHT),
        ("WAN 3 · LEO Starlink B", "Risiko bersama SRLG: P(SL-B buruk | SL-A buruk) = 0,64", AMBER, AMBER_LIGHT),
    ]
    for y0, (t, s, ec, fc) in zip(isp_y, isp_data):
        rbox(ax, 0.42, y0, 4.65, 0.88, fc=fc, ec=ec, lw=1.35, r=0.14)
        ax.text(0.60, y0 + 0.58, t, ha="left", va="center", fontsize=8.2, fontweight="bold", color=NAVY)
        ax.text(0.60, y0 + 0.25, s, ha="left", va="center", fontsize=7.0, color=SLATE)

    # SRLG pill cleanly placed between WAN 2 & WAN 3 with routed arrows around it
    ax.plot([5.10, 5.26, 5.26, 5.10], [5.58, 5.58, 4.82, 4.82], color=AMBER, lw=1.4, ls="--", zorder=5)
    ax.text(5.74, 5.20, "SRLG\n86× dasar", ha="center", va="center", fontsize=6.5, fontweight="bold", color="#B45309",
            bbox=dict(boxstyle="round,pad=0.22", fc=AMBER_LIGHT, ec=AMBER, lw=0.9), zorder=6)

    # Router box
    rbox(ax, 6.52, 5.05, 2.50, 1.80, fc=WHITE, ec=NAVY, lw=1.6, r=0.18)
    ax.text(7.77, 6.42, "MikroTik RB1100AHx4", ha="center", va="center", fontsize=8.3, fontweight="bold", color=NAVY)
    ax.text(7.77, 5.95, "PCC Rasio Statis 1:1:1", ha="center", va="center", fontsize=7.8, fontweight="bold", color=RED)
    ax.text(7.77, 5.42, "Hash 3 kelompok tetap:\n3/0 → FO | 3/1 → SL-A\n3/2 → SL-B", ha="center", va="center",
            fontsize=6.9, color=SLATE, linespacing=1.25)

    # Client box
    rbox(ax, 9.55, 5.15, 2.05, 1.60, fc=BLUE_PALE, ec=BLUE, lw=1.35, r=0.18)
    ax.text(10.575, 6.32, "Pelanggan LAN", ha="center", va="center", fontsize=8.3, fontweight="bold", color=NAVY)
    ax.text(10.575, 5.68, "Rerata 110 Mbps\nPuncak 174 Mbps\n(> FO 82 Mbps)", ha="center", va="center",
            fontsize=7.2, color=SLATE, linespacing=1.3)

    arrow(ax, 5.08, 6.79, 6.50, 6.42, color=GREEN, lw=1.5)
    arrow(ax, 5.08, 5.88, 6.50, 5.98, color=RED, lw=1.5)
    arrow(ax, 5.08, 4.46, 6.50, 5.28, color=AMBER, lw=1.5, rad=0.15)
    arrow(ax, 9.04, 5.95, 9.53, 5.95, color=NAVY, lw=1.6)

    # Bottom panel: Static PCC failure mechanism (explicitly labeled Ilustrasi Mekanisme)
    rbox(ax, 0.15, 0.15, 11.7, 3.65, fc=WHITE, ec=BORDER, lw=1.1, r=0.22, zorder=1)
    ax.text(0.42, 3.52, "B. Mengapa PCC Statis & Failover Heuristik Gagal Menjaga Keandalan  [Ilustrasi Mekanisme]",
            ha="left", va="center", fontsize=9.6, fontweight="bold", color=NAVY)

    # 3 step flow boxes showing static PCC & NAT commitment trap
    steps = [
        (0.42, "1. Starlink A Terdegradasi", "Packet loss naik & RTT melonjak\n(hujan tropis / transien 15 dtk)", RED, RED_LIGHT),
        (4.15, "2. Rasio Statis 1:1:1 Buta Kondisi", "PCC tetap memetakan 1/3 koneksi\nbaru ke bucket 3/1 (Starlink A)", RED, WHITE),
        (7.90, "3. Komitmen Per-Koneksi (NAT)", "Koneksi yg telanjur masuk tertambat\ndi jalur rusak sepanjang umur sesi", AMBER, AMBER_LIGHT),
    ]
    for sx, st, sd, ec, fc in steps:
        rbox(ax, sx, 1.85, 3.40, 1.32, fc=fc, ec=ec, lw=1.35, r=0.16)
        ax.text(sx + 1.70, 2.86, st, ha="center", va="center", fontsize=8.1, fontweight="bold", color=NAVY)
        ax.text(sx + 1.70, 2.28, sd, ha="center", va="center", fontsize=7.2, color=SLATE, linespacing=1.3)
    arrow(ax, 3.84, 2.51, 4.13, 2.51, color=RED, lw=1.6)
    arrow(ax, 7.57, 2.51, 7.88, 2.51, color=AMBER, lw=1.6)

    # Bottom comparison strip: Static vs Heuristic vs Need
    rbox(ax, 0.42, 0.40, 5.45, 1.15, fc=RED_LIGHT, ec=RED, lw=1.1, r=0.14)
    ax.text(0.62, 1.25, "Kelemahan Failover k-Sampel / Timer Heuristik:", ha="left", va="center",
            fontsize=7.9, fontweight="bold", color=RED)
    ax.text(0.62, 0.76, "Sensitif terhadap transien 15 dtk → osilasi status (flapping) tinggi\natau pemulihan prematur yang kembali menambatkan sesi ke jalur rusak.",
            ha="left", va="center", fontsize=7.1, color=SLATE, linespacing=1.28)

    rbox(ax, 6.12, 0.40, 5.45, 1.15, fc=GREEN_LIGHT, ec=GREEN, lw=1.2, r=0.14)
    ax.text(6.32, 1.25, "Kebutuhan Solusi yang Diusulkan:", ha="left", va="center",
            fontsize=7.9, fontweight="bold", color=GREEN)
    ax.text(6.32, 0.76, "Akumulasi bukti sekuensial (CUSUM 2 arah) + ambang evakuasi &\npemulihan asimetris yang menyesuaikan beban & headroom kapasitas.",
            ha="left", va="center", fontsize=7.1, color=SLATE, linespacing=1.28)

    plt.tight_layout(pad=0.08)
    plt.savefig(os.path.join(OUT_DIR, "fig_s02_topologi_pcc.png"), dpi=300, facecolor=WHITE)
    plt.close(fig)


# ==============================================================================
# 3. SLIDE 3: DATA EMPIRIS PRA-PENELITIAN (106 JAM & SESI 13 NOV vs 25 NOV)
# ==============================================================================
def make_s03_empiris():
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.8, 3.95), dpi=300, gridspec_kw={"width_ratios": [1.18, 1.0]})
    fig.patch.set_facecolor(WHITE)

    # Panel A: 19 sessions (~106 h, 13 Nov - 3 Dec 2026) status transitions across 3 WANs
    links = ["Starlink A\n(105,8 jam)", "Starlink B\n(106,0 jam)", "Fiber Optic\n(106,0 jam)"]
    k3 = [387, 320, 45]
    sym = [79, 60, 37]
    asym = [60, 50, 36]
    x = np.arange(len(links))
    w = 0.25

    b1 = ax1.bar(x - w, k3, w, label="k-sampel berturut (k=3)", color=RED, alpha=0.88, edgecolor=WHITE)
    b2 = ax1.bar(x, sym, w, label="CUSUM simetris (h=12)", color=AMBER, alpha=0.90, edgecolor=WHITE)
    b3 = ax1.bar(x + w, asym, w, label="CUSUM asimetris (h↓=12, h↑=48)", color=GREEN, alpha=0.92, edgecolor=WHITE)

    for bars, col in [(b1, RED), (b2, "#B45309"), (b3, GREEN)]:
        for bar in bars:
            h = bar.get_height()
            ax1.text(bar.get_x() + bar.get_width() / 2, h + 7, f"{int(h)}",
                     ha="center", va="bottom", fontsize=8.2, fontweight="bold", color=col)

    # Annotate -84.5% reduction on Starlink A (arrow cleanly above '60' label)
    ax1.annotate("−84,5%\n(3,66→0,57/jam)", xy=(0 + w, 92), xytext=(0.40, 268),
                 ha="center", fontsize=7.6, fontweight="bold", color=GREEN,
                 bbox=dict(boxstyle="round,pad=0.25", fc=GREEN_LIGHT, ec=GREEN, lw=0.9),
                 arrowprops=dict(arrowstyle="-|>", color=GREEN, lw=1.2, connectionstyle="arc3,rad=-0.16"))

    ax1.set_xticks(x)
    ax1.set_xticklabels(links, fontsize=8.5, fontweight="bold", color=NAVY)
    ax1.set_ylabel("Jumlah Perubahan Status (kali)", fontsize=8.6, fontweight="bold", color=SLATE)
    ax1.set_ylim(0, 445)
    ax1.set_title("A. Data Empiris 19 Sesi (13 Nov–3 Des 2026): Redaman Flapping",
                  fontsize=9.4, fontweight="bold", color=NAVY, pad=8, loc="left")
    ax1.grid(axis="y", linestyle="--", alpha=0.35, color="#94A3B8")
    ax1.set_axisbelow(True)
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)
    ax1.legend(frameon=True, facecolor=WHITE, edgecolor=BORDER, fontsize=7.5, loc="upper right")

    # Panel B: Why fixed asymmetry is NOT universally optimal (Sesi 13 Nov vs Sesi 25 Nov)
    policies = ["PCC Statis\n1:1:1", "k-sampel\n(k=3)", "CUSUM\nSimetris", "CUSUM\nAsim. (×4)", "CUSUM\nAsim. (×8)"]
    nov13_E = [6.62, 6.24, 1.53, 0.18, np.nan]   # Sesi 13 Nov (real degradation)
    nov25_E = [1.71, np.nan, 1.69, np.nan, 1.52]  # Sesi 25 Nov (short ~4s episodes)

    # Clean grouped visual for the two contrasting sessions
    cats = ["Sesi 13 Nov\n(Degradasi Nyata)", "Sesi 25 Nov\n(Transien ~4 dtk)"]
    # Plot horizontal comparative bars of Exposure E (%)
    y_pos = np.array([4.2, 3.2, 2.2, 1.2,  -0.3, -1.3, -2.3])
    vals =  [6.62, 6.24, 1.53, 0.18,  1.71, 1.69, 1.52]
    lbls = [
        "13 Nov · PCC Statis 1:1:1",
        "13 Nov · k-sampel (55/jam)",
        "13 Nov · CUSUM Simetris (16,9/jam)",
        "13 Nov · CUSUM Asim. ×4 (1,6/jam)",
        "25 Nov · PCC Statis 1:1:1",
        "25 Nov · CUSUM Simetris",
        "25 Nov · CUSUM Asim. ×8 (tahan 21% kap.!)",
    ]
    cols = [RED, "#DC2626", AMBER, GREEN, BLUE, "#60A5FA", "#7C3AED"]

    bars2 = ax2.barh(y_pos, vals, height=0.66, color=cols, alpha=0.88, edgecolor=WHITE)
    ax2.axhline(0.45, color=BORDER, lw=1.1, ls="--")
    for b, v, idx in zip(bars2, vals, range(len(vals))):
        extra = "  ← Efektif!" if idx == 3 else ("  ← Mahal (U=21%)" if idx == 6 else "")
        tcol = GREEN if idx == 3 else ("#6D28D9" if idx == 6 else SLATE)
        v_id = f"{v:.2f}".replace(".", ",")
        ax2.text(v + 0.12, b.get_y() + b.get_height()/2, f"{v_id}%{extra}",
                 va="center", ha="left", fontsize=7.6, fontweight="bold" if idx in (3, 6) else "normal", color=tcol)

    ax2.set_yticks(y_pos)
    ax2.set_yticklabels(lbls, fontsize=7.6, color=NAVY)
    ax2.set_xlim(0, 8.6)
    ax2.set_xlabel("Paparan Koneksi pada Jalur Terdegradasi, E (%)", fontsize=8.4, fontweight="bold", color=SLATE)
    ax2.set_title("B. Bukti Perlunya Ambang Adaptif (Data Pra-Penelitian)",
                  fontsize=9.4, fontweight="bold", color=NAVY, pad=8, loc="left")
    ax2.grid(axis="x", linestyle="--", alpha=0.35, color="#94A3B8")
    ax2.set_axisbelow(True)
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)

    plt.tight_layout(pad=0.6)
    plt.savefig(os.path.join(OUT_DIR, "fig_s03_empiris.png"), dpi=300, facecolor=WHITE)
    plt.close(fig)


# ==============================================================================
# 4. SLIDE 5: NOVELTY — ASIMETRI KOMITMEN PER-KONEKSI & ADAPTASI HEADROOM
# ==============================================================================
def make_s05_novelty_diagram():
    fig, ax = plt.subplots(figsize=(6.8, 5.15), dpi=300)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 8.2)
    ax.axis("off")
    fig.patch.set_facecolor(WHITE)

    # Top block: Asymmetric consequences of per-connection commitment
    rbox(ax, 0.15, 4.45, 9.7, 3.55, fc=BG_SOFT, ec=BORDER, lw=1.1, r=0.22)
    ax.text(0.40, 7.72, "A. Mengapa Konsekuensi Keputusan Per-Koneksi Bersifat Asimetris?",
            ha="left", va="center", fontsize=9.2, fontweight="bold", color=NAVY)

    # Left error box
    rbox(ax, 0.40, 4.75, 4.45, 2.65, fc=RED_LIGHT, ec=RED, lw=1.35, r=0.16)
    ax.text(2.625, 7.08, "Telat Evakuasi / Pulih Prematur", ha="center", va="center",
            fontsize=8.4, fontweight="bold", color=RED)
    ax.text(2.625, 6.45, "Biaya Paparan:  λ · w · E[min(L, G)]", ha="center", va="center",
            fontsize=8.0, fontweight="bold", color=NAVY,
            bbox=dict(boxstyle="round,pad=0.22", fc=WHITE, ec=RED, lw=0.8))
    ax.text(2.625, 5.45, "• Koneksi baru tertambat di jalur rusak\n  sepanjang umur sesi (L) hingga tuntas\n• Konsekuensi TINGGI bagi QoS klien\n→ Evakuasi cepat (h↓ kecil), pulih hati-hati (h↑ besar)",
            ha="center", va="center", fontsize=7.0, color=SLATE, linespacing=1.32)

    # Right error box
    rbox(ax, 5.15, 4.75, 4.45, 2.65, fc=AMBER_LIGHT, ec=AMBER, lw=1.35, r=0.16)
    ax.text(7.375, 7.08, "Evakuasi Palsu / Telat Pulih", ha="center", va="center",
            fontsize=8.4, fontweight="bold", color="#B45309")
    ax.text(7.375, 6.45, r"Biaya Kapasitas:  $\beta(H) \cdot c_i$", ha="center", va="center",
            fontsize=8.0, fontweight="bold", color=NAVY,
            bbox=dict(boxstyle="round,pad=0.22", fc=WHITE, ec=AMBER, lw=0.8))
    ax.text(7.375, 5.45, "• Hanya menahan kapasitas jalur sehat\n• Murah saat headroom longgar (H besar)\n• Mahal saat jam sibuk (H → 0, β(H) naik!)\n→ Asimetri harus mengecil saat H menipis",
            ha="center", va="center", fontsize=7.0, color=SLATE, linespacing=1.32)

    # Bottom block: Dynamic regime shift based on headroom H
    rbox(ax, 0.15, 0.15, 9.7, 4.00, fc=WHITE, ec=BLUE, lw=1.35, r=0.22)
    ax.text(0.40, 3.85, "B. Adaptasi Otomatis Rasio Ambang (h↑ vs h↓) Terhadap Headroom Kapasitas",
            ha="left", va="center", fontsize=9.1, fontweight="bold", color=NAVY)

    # Regime 1: Loose headroom
    rbox(ax, 0.40, 1.98, 9.2, 1.50, fc=GREEN_LIGHT, ec=GREEN, lw=1.2, r=0.14)
    ax.text(0.62, 3.16, "Kondisi 1 · Headroom Longgar (Jam Normal, H besar → β(H) kecil)",
            ha="left", va="center", fontsize=8.0, fontweight="bold", color=GREEN)
    # Threshold bar visual
    rbox(ax, 0.62, 2.22, 2.2, 0.58, fc=RED, ec=RED, lw=0.8, r=0.08)
    ax.text(1.72, 2.51, "h↓ kecil (cepat evakuasi)", ha="center", va="center", fontsize=7.1, color=WHITE, fontweight="bold")
    rbox(ax, 3.05, 2.22, 6.30, 0.58, fc=BLUE, ec=BLUE, lw=0.8, r=0.08)
    ax.text(6.20, 2.51, "h↑ jauh lebih besar — zona penyangga lebar (sangat hati-hati pulih)",
            ha="center", va="center", fontsize=7.1, color=WHITE, fontweight="bold")

    # Regime 2: Tight headroom
    rbox(ax, 0.40, 0.35, 9.2, 1.45, fc=AMBER_LIGHT, ec=AMBER, lw=1.2, r=0.14)
    ax.text(0.62, 1.48, "Kondisi 2 · Headroom Menipis (Jam Sibuk, H → 0 → β(H) membesar)",
            ha="left", va="center", fontsize=8.0, fontweight="bold", color="#B45309")
    rbox(ax, 0.62, 0.58, 3.55, 0.58, fc=RED, ec=RED, lw=0.8, r=0.08)
    ax.text(2.395, 0.87, "h↓ naik (cegah evakuasi palsu)", ha="center", va="center", fontsize=7.1, color=WHITE, fontweight="bold")
    rbox(ax, 4.40, 0.58, 4.95, 0.58, fc=BLUE, ec=BLUE, lw=0.8, r=0.08)
    ax.text(6.875, 0.87, "h↑ turun — asimetri menyempit (pulih lebih cepat)",
            ha="center", va="center", fontsize=7.1, color=WHITE, fontweight="bold")

    plt.tight_layout(pad=0.08)
    plt.savefig(os.path.join(OUT_DIR, "fig_s05_novelty.png"), dpi=300, facecolor=WHITE)
    plt.close(fig)


# ==============================================================================
# 5. SLIDE 6: TAHAPAN NDLC + JADWAL 3 BULAN + 3 JENJANG VALIDASI
# ==============================================================================
def make_s06_ndlc_roadmap():
    fig, ax = plt.subplots(figsize=(12.2, 3.05), dpi=300)
    ax.set_xlim(0, 12.6)
    ax.set_ylim(0, 3.25)
    ax.axis("off")
    fig.patch.set_facecolor(WHITE)

    stages = [
        ("1. Analysis", "Bulan 1", "Studi literatur &\nrekaman baseline\n≥14 hari (API-SSL)", NAVY, BLUE_PALE),
        ("2. Design", "Bulan 1", "Model 2-loop,\nCUSUM, ambang,\nJSONL & SRLG", BLUE, BLUE_PALE),
        ("3. Simulation\nPrototyping", "Bulan 1–2", "Replay offline &\ntc/netem (PCC &\nnftables Linux)", BLUE, BLUE_LIGHT),
        ("4. Implementation", "Bulan 2", "Mode bayangan →\nfase aktif terbatas\n+ instant rollback", AMBER, AMBER_LIGHT),
        ("5. Monitoring", "Bulan 2–3", "Kuasi-eksperimen\nSkenario A–E:\nE, U, F & QoS", GREEN, GREEN_LIGHT),
        ("6. Management", "Bulan 3", "Uji statistik H1/H2,\nstratifikasi &\ndokumentasi", NAVY, BG_SOFT),
    ]

    xs = np.linspace(0.15, 10.55, 6)
    bw = 1.85
    for idx, (title, mo, desc, ec, fc) in enumerate(stages):
        x0 = xs[idx]
        # Month pill on top
        rbox(ax, x0 + 0.30, 2.74, bw - 0.60, 0.36, fc=ec, ec=ec, lw=0.8, r=0.14)
        ax.text(x0 + bw/2, 2.92, mo, ha="center", va="center", fontsize=7.6, fontweight="bold", color=WHITE)

        # Main stage box
        rbox(ax, x0, 0.88, bw, 1.72, fc=fc, ec=ec, lw=1.4, r=0.18)
        ax.text(x0 + bw/2, 2.26, title, ha="center", va="center", fontsize=8.4, fontweight="bold", color=NAVY, linespacing=1.12)
        ax.plot([x0 + 0.16, x0 + bw - 0.16], [1.90, 1.90], color=ec, lw=0.7, alpha=0.45)
        ax.text(x0 + bw/2, 1.38, desc, ha="center", va="center", fontsize=7.2, color=SLATE, linespacing=1.28)

        if idx < 5:
            arrow(ax, x0 + bw + 0.02, 1.74, xs[idx + 1] - 0.02, 1.74, color=SLATE, lw=1.45)

    # Bottom progressive validation bar spanning full width cleanly
    rbox(ax, 0.35, 0.12, 11.90, 0.54, fc="#F1F5F9", ec=BLUE, lw=1.1, r=0.14, ls="--")
    ax.text(6.30, 0.39,
            "Validasi Berjenjang Aman-Produksi:   (1) Replay Offline (masukan identik)   →   (2) Shadow Mode (read-only)   →   (3) Produksi Aktif + Rollback",
            ha="center", va="center", fontsize=7.9, fontweight="bold", color=NAVY)

    plt.tight_layout(pad=0.05)
    plt.savefig(os.path.join(OUT_DIR, "fig_s06_ndlc.png"), dpi=300, facecolor=WHITE)
    plt.close(fig)


# ==============================================================================
# 6. SLIDE 7: FLOWCHART DUA LOOP (100% SINKRON DENGAN GAMBAR TERBARU)
# ==============================================================================
def make_s07_flowchart_dua_loop():
    fig, ax = plt.subplots(figsize=(8.6, 5.65), dpi=300)
    ax.set_xlim(0, 13.0)
    ax.set_ylim(0, 10.6)
    ax.axis("off")
    fig.patch.set_facecolor(WHITE)

    def box(cx, cy, w, h, txt, fc=WHITE, ec=NAVY, lw=1.2, fs=7.3, bold=False, r=0.06):
        p = FancyBboxPatch((cx - w/2, cy - h/2), w, h, boxstyle=f"round,pad=0,rounding_size={r}",
                           fc=fc, ec=ec, lw=lw, zorder=4)
        ax.add_patch(p)
        ax.text(cx, cy, txt, ha="center", va="center", fontsize=fs,
                fontweight="bold" if bold else "normal", color=NAVY, linespacing=1.18, zorder=5)

    def para(cx, cy, w, h, txt, skew=0.22, fc=BLUE_PALE, ec=BLUE, lw=1.2, fs=7.2):
        pts = [(cx - w/2 + skew, cy + h/2), (cx + w/2 + skew, cy + h/2),
               (cx + w/2 - skew, cy - h/2), (cx - w/2 - skew, cy - h/2)]
        ax.add_patch(Polygon(pts, closed=True, fc=fc, ec=ec, lw=lw, zorder=4))
        ax.text(cx, cy, txt, ha="center", va="center", fontsize=fs, color=NAVY, linespacing=1.18, zorder=5)

    def diamond(cx, cy, w, h, txt, fc=AMBER_LIGHT, ec=AMBER, lw=1.3, fs=7.2):
        pts = [(cx, cy + h/2), (cx + w/2, cy), (cx, cy - h/2), (cx - w/2, cy)]
        ax.add_patch(Polygon(pts, closed=True, fc=fc, ec=ec, lw=lw, zorder=4))
        ax.text(cx, cy, txt, ha="center", va="center", fontsize=fs, fontweight="bold", color=NAVY, linespacing=1.15, zorder=5)

    def oval(cx, cy, w, h, txt, fc=NAVY, ec=NAVY, fs=7.8):
        p = FancyBboxPatch((cx - w/2, cy - h/2), w, h, boxstyle=f"round,pad=0,rounding_size={h/2}",
                           fc=fc, ec=ec, lw=1.3, zorder=4)
        ax.add_patch(p)
        ax.text(cx, cy, txt, ha="center", va="center", fontsize=fs, fontweight="bold", color=WHITE, zorder=5)

    def arr(p1, p2, col=SLATE, lw=1.25):
        ax.annotate("", xy=p2, xytext=p1,
                    arrowprops=dict(arrowstyle="-|>", color=col, lw=lw, mutation_scale=10), zorder=6)

    # Outer loop enclosures (thin dashed)
    rbox(ax, 0.25, 0.62, 7.15, 9.75, fc="#FAFCFF", ec="#64748B", lw=1.0, r=0.14, ls="--", zorder=1)
    ax.text(0.48, 10.12, "Loop Cepat (±6 detik) — Deteksi & Eksekusi", ha="left", va="center",
            fontsize=8.6, fontweight="bold", color=NAVY, zorder=5)

    rbox(ax, 7.80, 0.62, 4.95, 9.75, fc="#F8FAFC", ec="#64748B", lw=1.0, r=0.14, ls="--", zorder=1)
    ax.text(8.02, 10.12, "Loop Lambat (2 menit) — Adaptasi Ambang", ha="left", va="center",
            fontsize=8.6, fontweight="bold", color=NAVY, zorder=5)

    # THICK DASHED NOVELTY BOUNDING BOX spanning both loops (4 core blocks)
    rbox(ax, 1.15, 4.18, 10.95, 2.48, fc=AMBER_LIGHT, ec=NAVY, lw=2.2, r=0.12, ls=(0, (6, 3)), zorder=2, alpha=0.22)
    rbox(ax, 1.15, 4.18, 10.95, 2.48, fc="none", ec=NAVY, lw=2.1, r=0.12, ls=(0, (6, 3)), zorder=5)

    # LEFT LOOP (cx = 4.05)
    lx = 4.05
    oval(lx, 9.55, 4.4, 0.54, "Mulai dan Inisialisasi Sistem")
    para(lx, 8.65, 4.7, 0.62, "Pengambilan Data Packet Loss & RTT\n(2 Target Ping: FO, Starlink A & B)")
    box(lx, 7.82, 4.6, 0.44, "Penyimpanan Sampel JSONL")
    box(lx, 7.05, 4.6, 0.56, "Klasifikasi Pola Pengamatan (00/01/10/11)\ndan Perhitungan LLR")
    # Actually let's place CUSUM update slightly above novelty box: adjust vertical spacing cleanly!
    # Wait: 7.05 bottom is 6.77, novelty box top is 6.66 -> wait we need CUSUM update box too!
    # Let's clear and compute exact non-overlapping y coordinates!
    plt.close(fig)

    # Clean exact coordinate layout
    fig, ax = plt.subplots(figsize=(8.6, 5.75), dpi=300)
    ax.set_xlim(0, 13.0)
    ax.set_ylim(0, 11.4)
    ax.axis("off")
    fig.patch.set_facecolor(WHITE)

    # Outer loop containers
    rbox(ax, 0.22, 0.62, 7.30, 10.55, fc="#FAFCFF", ec="#64748B", lw=1.0, r=0.15, ls="--", zorder=1)
    ax.text(0.45, 10.92, "Loop Cepat (±6 detik)", ha="left", va="center",
            fontsize=8.8, fontweight="bold", color=NAVY, zorder=5)

    rbox(ax, 7.88, 0.62, 4.90, 10.55, fc="#F8FAFC", ec="#64748B", lw=1.0, r=0.15, ls="--", zorder=1)
    ax.text(8.10, 10.92, "Loop Lambat (2 menit)", ha="left", va="center",
            fontsize=8.8, fontweight="bold", color=NAVY, zorder=5)

    # Novelty box spanning y=4.22 to y=6.58
    rbox(ax, 1.25, 4.20, 10.75, 2.38, fc=AMBER_LIGHT, ec="none", lw=0, r=0.12, zorder=2, alpha=0.28)
    rbox(ax, 1.25, 4.20, 10.75, 2.38, fc="none", ec=NAVY, lw=2.1, r=0.12, ls=(0, (6, 3)), zorder=5)

    lx = 4.15
    rx = 10.12

    # Left nodes
    oval(lx, 10.35, 4.4, 0.52, "Mulai dan Inisialisasi Sistem")
    para(lx, 9.48, 4.75, 0.62, "Pengambilan Data Packet Loss & RTT\n(2 Target Ping: FO, Starlink A & B)", skew=0.20)
    box(lx, 8.66, 4.65, 0.44, "Penyimpanan Sampel JSONL")
    box(lx, 7.88, 4.65, 0.56, "Klasifikasi Pola (00/01/10/11) & Hitung LLR")
    box(lx, 7.06, 4.65, 0.52, "Pembaruan Statistik CUSUM Dua Arah Setiap WAN", fc=BLUE_PALE, ec=BLUE)

    # Inside Novelty Box (Left)
    box(lx, 6.02, 4.65, 0.62, "Perbandingan Akumulasi Bukti CUSUM\ndengan Ambang Evakuasi & Pemulihan Aktif",
        fc=WHITE, ec=BLUE, lw=1.4, bold=True)
    diamond(lx, 4.86, 3.30, 0.92, "Status Jalur\nBerubah?")

    # Below Novelty Box (Left)
    box(lx, 3.62, 4.65, 0.58, "Reset CUSUM & Jalankan Peta Aksi\nBerbasis Risiko Bersama (SRLG)", fc=GREEN_LIGHT, ec=GREEN)
    box(lx, 2.82, 4.65, 0.54, "Kuantisasi Bobot ke N Kelompok Hash\n(Perubahan Minimal)")
    diamond(lx, 1.98, 3.10, 0.72, "Pemetaan Hash\nBerubah?", fc=BLUE_PALE, ec=BLUE)
    box(lx, 1.32, 4.45, 0.40, "Perbarui Pemetaan PCC melalui API-SSL*", fc=WHITE, ec=NAVY)
    para(lx, 0.86, 4.20, 0.36, "Pencatatan Log Keputusan", skew=0.15, fc="#F1F5F9", ec=SLATE, fs=7.0)

    # Wait: check y gaps between diamond(1.98, h=0.72 -> bot=1.62) and box(1.32, h=0.40 -> top=1.52): gap=0.10 (tight)!
    # Let's give slightly more breathing room at bottom by shifting bottom panel cleanly — let's check:
    # Actually let's adjust heights slightly so every vertical arrow has >=0.24 units of clear arrow stem!
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(8.6, 5.95), dpi=300)
    ax.set_xlim(0, 13.0)
    ax.set_ylim(0, 12.2)
    ax.axis("off")
    fig.patch.set_facecolor(WHITE)

    rbox(ax, 0.22, 0.62, 7.38, 11.35, fc="#FAFCFF", ec="#64748B", lw=1.0, r=0.15, ls="--", zorder=1)
    ax.text(0.45, 11.72, "Loop Cepat (±6 detik)", ha="left", va="center",
            fontsize=8.8, fontweight="bold", color=NAVY, zorder=5)

    rbox(ax, 7.95, 0.62, 4.83, 11.35, fc="#F8FAFC", ec="#64748B", lw=1.0, r=0.15, ls="--", zorder=1)
    ax.text(8.18, 11.72, "Loop Lambat (2 menit)", ha="left", va="center",
            fontsize=8.8, fontweight="bold", color=NAVY, zorder=5)

    # Thick dashed novelty box spanning both loops (y=4.85..7.25)
    rbox(ax, 1.25, 4.82, 10.75, 2.48, fc=AMBER_LIGHT, ec="none", lw=0, r=0.12, zorder=2, alpha=0.25)
    rbox(ax, 1.25, 4.82, 10.75, 2.48, fc="none", ec=NAVY, lw=2.2, r=0.12, ls=(0, (6, 3)), zorder=5)

    lx = 4.18
    rx = 10.18

    # Left column y-centers (generous spacing)
    oval(lx, 11.18, 4.30, 0.50, "Mulai dan Inisialisasi Sistem")
    para(lx, 10.28, 4.65, 0.62, "Pengambilan Data Packet Loss & RTT\n(2 Target Ping: FO, Starlink A & B)", skew=0.20)
    box(lx, 9.40, 4.55, 0.44, "Penyimpanan Sampel JSONL")
    box(lx, 8.62, 4.55, 0.54, "Klasifikasi Pola Pengamatan (00/01/10/11)\ndan Perhitungan LLR")
    box(lx, 7.78, 4.55, 0.52, "Pembaruan Statistik CUSUM Dua Arah\nSetiap WAN", fc=BLUE_PALE, ec=BLUE)

    # Inside novelty box (Left)
    box(lx, 6.72, 4.55, 0.64, "Perbandingan Akumulasi Bukti CUSUM\ndengan Ambang Evakuasi & Pemulihan Aktif",
        fc=WHITE, ec=BLUE, lw=1.45, bold=True)
    diamond(lx, 5.48, 3.25, 0.94, "Status Jalur\nBerubah?")

    # Below novelty box (Left)
    box(lx, 4.18, 4.55, 0.56, "Reset CUSUM & Jalankan Peta Aksi\nBerbasis Risiko Bersama (SRLG)", fc=GREEN_LIGHT, ec=GREEN)
    box(lx, 3.32, 4.55, 0.54, "Kuantisasi Bobot ke N Kelompok Hash\n(Perubahan Minimal)")
    diamond(lx, 2.38, 3.15, 0.78, "Pemetaan Hash\nBerubah?", fc=BLUE_PALE, ec=BLUE)
    box(lx, 1.54, 4.35, 0.44, "Perbarui Pemetaan PCC melalui API-SSL*", fc=WHITE, ec=NAVY)
    para(lx, 0.92, 4.05, 0.40, "Pencatatan Log Keputusan", skew=0.16, fc="#F1F5F9", ec=SLATE)

    # Left vertical arrows
    arr((lx, 10.93), (lx, 10.59))
    arr((lx, 9.97), (lx, 9.62))
    arr((lx, 9.18), (lx, 8.89))
    arr((lx, 8.35), (lx, 8.04))
    arr((lx, 7.52), (lx, 7.04))
    arr((lx, 6.40), (lx, 5.95))
    arr((lx, 5.01), (lx, 4.46))
    ax.text(lx + 0.16, 4.66, "Ya", ha="left", va="center", fontsize=7.2, fontweight="bold", color=GREEN)
    arr((lx, 3.90), (lx, 3.59))
    arr((lx, 3.05), (lx, 2.77))
    arr((lx, 1.99), (lx, 1.76))
    ax.text(lx + 0.16, 1.88, "Ya", ha="left", va="center", fontsize=7.2, fontweight="bold", color=BLUE)
    arr((lx, 1.32), (lx, 1.12))

    # Left feedback loops (Tidak on Status Jalur Berubah? & bottom return)
    ax.plot([lx - 1.625, 0.78, 0.78], [5.48, 5.48, 10.28], color=SLATE, lw=1.2, zorder=5)
    arr((0.78, 10.28), (lx - 2.325 + 0.10, 10.28))
    ax.text(1.90, 5.62, "Tidak", ha="center", va="bottom", fontsize=7.1, fontweight="bold", color=RED)
    ax.text(1.90, 5.34, "Pertahankan\nstatus", ha="center", va="top", fontsize=6.5, color=MUTED, style="italic")

    # Bottom return from Pencatatan Log Keputusan to left return line
    ax.plot([lx - 2.18, 0.78, 0.78], [0.92, 0.92, 5.48], color=SLATE, lw=1.2, zorder=5)
    ax.text(0.55, 7.90, "Siklus berikutnya (±6 detik)", ha="center", va="center",
            rotation=90, fontsize=6.9, color=MUTED, style="italic")

    # Right branch on Pemetaan Hash Berubah? -> Tidak -> Pencatatan Log Keputusan
    ax.plot([lx + 1.575, 6.86, 6.86], [2.38, 2.38, 0.92], color=SLATE, lw=1.2, zorder=5)
    arr((6.86, 0.92), (lx + 2.02, 0.92))
    ax.text(6.30, 2.48, "Tidak", ha="center", va="bottom", fontsize=7.1, fontweight="bold", color=SLATE)
    ax.text(7.14, 1.65, "Pertahankan\npemetaan", ha="center", va="center", rotation=270,
            fontsize=6.3, color=MUTED, style="italic", linespacing=1.1)

    # RIGHT LOOP (rx = 10.18)
    para(rx, 9.75, 3.45, 0.78, "Pengambilan Data Beban Trafik,\nKapasitas, Stok, & Laju\nKoneksi Baru", skew=0.18)
    box(rx, 8.28, 3.40, 0.64, "Estimasi Umur Koneksi\ndan Parameter Operasional")

    # Inside novelty box (Right)
    box(rx, 6.72, 3.40, 0.56, "Perhitungan Headroom\nKapasitas", fc=WHITE, ec=AMBER, lw=1.4, bold=True)
    box(rx, 5.48, 3.40, 0.76, "Penentuan Ambang Evakuasi &\nPemulihan Adaptif\n(Fungsi Objektif)",
        fc=WHITE, ec=AMBER, lw=1.45, bold=True)

    # Below novelty box (Right)
    para(rx, 3.92, 3.45, 0.68, "Pengiriman Nilai Ambang Aktif\nke Keputusan Loop Cepat", skew=0.18, fc=AMBER_LIGHT, ec=AMBER)

    # Parallel start arrow from Mulai -> Right loop
    ax.plot([lx + 2.15, rx], [11.18, 11.18], color=BLUE, lw=1.3, zorder=5)
    arr((rx, 11.18), (rx, 10.14), col=BLUE, lw=1.3)
    ax.text(8.95, 11.30, "Berjalan paralel", ha="center", va="bottom", fontsize=7.0, color=BLUE, style="italic", fontweight="bold")

    # Right vertical arrows
    arr((rx, 9.36), (rx, 8.60))
    arr((rx, 7.96), (rx, 7.00))
    arr((rx, 6.44), (rx, 5.86))
    arr((rx, 5.10), (rx, 4.26))

    # Coupling arrow: Pengiriman Nilai Ambang Aktif -> Perbandingan CUSUM
    ax.plot([rx - 1.725 - 0.08, 7.72, 7.72], [3.92, 3.92, 6.72], color=AMBER, lw=1.6, zorder=6)
    arr((7.72, 6.72), (lx + 2.275, 6.72), col=AMBER, lw=1.6)

    # Right loop return (2 menit)
    ax.plot([rx, rx, 12.42, 12.42], [3.58, 2.95, 2.95, 9.75], color=SLATE, lw=1.2, zorder=5)
    arr((12.42, 9.75), (rx + 1.725 + 0.08, 9.75))
    ax.text(12.58, 6.45, "Siklus berikutnya (2 menit)", ha="center", va="center",
            rotation=270, fontsize=6.9, color=MUTED, style="italic")

    # Footnote
    ax.text(6.50, 0.25,
            "*Keterangan: PCC MikroTik berperan sebagai aktuator implementasi. Perubahan pemetaan PCC hanya berlaku untuk koneksi baru, sedangkan koneksi lama tetap pada gateway awal (tambatan NAT).",
            ha="center", va="center", fontsize=6.7, color=SLATE, style="italic")

    plt.tight_layout(pad=0.05)
    plt.savefig(os.path.join(OUT_DIR, "fig_s07_flowchart_dua_loop.png"), dpi=300, facecolor=WHITE)
    plt.close(fig)


# ==============================================================================
# 7. SLIDE 8: 4 MEKANISME INTI (KALIBRASI TABEL 5-6, CUSUM, HEADROOM, SRLG)
# ==============================================================================
def make_s08_empat_mekanisme():
    fig = plt.figure(figsize=(12.2, 5.25), dpi=300)
    fig.patch.set_facecolor(WHITE)
    gs = fig.add_gridspec(2, 2, hspace=0.38, wspace=0.22, left=0.05, right=0.98, top=0.94, bottom=0.08)

    # Panel 1: Real calibration numbers (Tabel 6) — Tunda Evakuasi vs Tunda Pulih
    ax1 = fig.add_subplot(gs[0, 0])
    jalur = ["Starlink A\n(ℓ(11)=3,63)", "Starlink B\n(ℓ(11)=3,74)", "Fiber Optic\n(ℓ(11)=8,48)"]
    t_ev = [101, 98, 38]
    t_up = [276, 273, 251]
    x = np.arange(len(jalur))
    w = 0.32
    b1 = ax1.bar(x - w/2, t_ev, w, label="Tunda Evakuasi (s)", color=RED, alpha=0.88)
    b2 = ax1.bar(x + w/2, t_up, w, label="Tunda Pemulihan (s)", color=BLUE, alpha=0.88)
    for b, c in [(b1, RED), (b2, BLUE)]:
        for bar in b:
            h = bar.get_height()
            ax1.text(bar.get_x() + bar.get_width()/2, h + 6, f"≈{int(h)}s",
                     ha="center", va="bottom", fontsize=7.6, fontweight="bold", color=c)
    ax1.set_xticks(x)
    ax1.set_xticklabels(jalur, fontsize=7.8, fontweight="bold", color=NAVY)
    ax1.set_ylabel("Tunda Deteksi (detik)", fontsize=8.0, fontweight="bold", color=SLATE)
    ax1.set_ylim(0, 385)
    ax1.set_title("1. Kalibrasi LLR & Tunda Deteksi (Data Empiris Tabel 6)", fontsize=9.0, fontweight="bold", color=NAVY, loc="left")
    ax1.legend(fontsize=7.2, ncol=2, frameon=True, facecolor=WHITE, edgecolor=BORDER, loc="upper right")
    ax1.grid(axis="y", ls="--", alpha=0.35)
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)

    # Panel 2: Conceptual Two-Sided Asymmetric CUSUM trajectory
    ax2 = fig.add_subplot(gs[0, 1])
    t = np.arange(0, 46)
    s_down = np.zeros_like(t, dtype=float)
    s_up = np.zeros_like(t, dtype=float)
    h_down, h_up = 12.0, 28.0
    # Illustrative scenario: healthy (0..8), degraded (9..16), stays degraded until recovered (17..35), healthy (36..45)
    llr = np.zeros_like(t, dtype=float)
    llr[0:9] = -0.3
    llr[4] = 3.6  # single transient spike (filtered!)
    llr[9:15] = 3.6
    llr[15:20] = 3.6
    llr[20:46] = -1.8  # recovery evidence
    status = "SEHAT"
    for k in range(1, len(t)):
        if status == "SEHAT":
            s_down[k] = max(0, s_down[k-1] + llr[k])
            s_up[k] = 0
            if s_down[k] >= h_down:
                status = "DIEVAKUASI"
                s_down[k] = h_down
        else:
            s_up[k] = max(0, s_up[k-1] - llr[k])
            s_down[k] = 0
            if s_up[k] >= h_up:
                status = "SEHAT"
                s_up[k] = h_up

    ax2.plot(t, s_down, color=RED, lw=2.0, label="S↓ (bukti degradasi)")
    ax2.plot(t, s_up, color=GREEN, lw=2.0, label="S↑ (bukti pemulihan)")
    ax2.axhline(h_down, color=RED, ls="--", lw=1.2, label="Ambang evakuasi h↓(t)")
    ax2.axhline(h_up, color=GREEN, ls="--", lw=1.2, label="Ambang pulih h↑(t) > h↓(t)")
    ax2.axvspan(12, 36, color=AMBER_LIGHT, alpha=0.35, label="Status DIEVAKUASI (zona penyangga)")
    ax2.annotate("Transien\ndiredam", xy=(4, 4.0), xytext=(1.2, 16.5), fontsize=7.0, color=SLATE,
                 arrowprops=dict(arrowstyle="->", color=SLATE, lw=0.9))
    ax2.annotate("Evakuasi\ncepat", xy=(11.5, 12.2), xytext=(7.2, 22.0), fontsize=7.1, fontweight="bold", color=RED,
                 arrowprops=dict(arrowstyle="->", color=RED, lw=1.0))
    ax2.annotate("Pulih setelah\nbukti kuat", xy=(35.6, 27.5), xytext=(37.2, 19.5), ha="left", fontsize=7.1, fontweight="bold", color=GREEN,
                 arrowprops=dict(arrowstyle="->", color=GREEN, lw=1.0))
    ax2.set_ylim(-1, 41)
    ax2.set_xlim(-0.5, 47.5)
    ax2.set_xlabel("Siklus Pengamatan (k)", fontsize=8.0, color=SLATE)
    ax2.set_ylabel("Statistik CUSUM", fontsize=8.0, fontweight="bold", color=SLATE)
    ax2.set_title("2. Histeresis Asimetris CUSUM Dua Arah  [Ilustrasi Konsep]", fontsize=9.0, fontweight="bold", color=NAVY, loc="left")
    ax2.legend(fontsize=6.6, ncol=2, frameon=True, facecolor=WHITE, edgecolor=BORDER, loc="upper left")
    ax2.grid(ls="--", alpha=0.3)
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)

    # Panel 3: Headroom -> Adaptive Threshold Ratio (Conceptual trend from Eq. 7-9)
    ax3 = fig.add_subplot(gs[1, 0])
    H = np.linspace(0.05, 0.70, 60)
    beta = 1.0 / (H + 0.08)
    # Qualitative normalized threshold behavior: h_down rises with beta, h_up drops with beta
    h_d_curve = 9.0 + 3.2 * np.log(beta / beta[-1] + 1.0)
    h_u_curve = 38.0 - 9.5 * np.log(beta / beta[-1] + 1.0)
    ax3.plot(H * 100, h_u_curve, color=BLUE, lw=2.2, label="Ambang Pemulihan h↑(H)")
    ax3.plot(H * 100, h_d_curve, color=RED, lw=2.2, label="Ambang Evakuasi h↓(H)")
    ax3.fill_between(H * 100, h_d_curve, h_u_curve, color=AMBER_LIGHT, alpha=0.45, label="Lebar Asimetri (Zona Histeresis)")
    ax3.annotate("Headroom sempit\n(jam sibuk):\nasimetri mengecil", xy=(10, 19), xytext=(15, 29),
                 fontsize=7.0, fontweight="bold", color="#B45309",
                 arrowprops=dict(arrowstyle="->", color=AMBER, lw=1.1))
    ax3.annotate("Headroom longgar:\npulih ekstra hati-hati", xy=(60, 31.2), xytext=(37, 36.8),
                 fontsize=7.0, fontweight="bold", color=BLUE,
                 arrowprops=dict(arrowstyle="->", color=BLUE, lw=1.1))
    ax3.set_xlabel("Headroom Kapasitas Jalur Sehat, H (%)", fontsize=8.0, fontweight="bold", color=SLATE)
    ax3.set_ylabel("Nilai Ambang (relatif)", fontsize=8.0, fontweight="bold", color=SLATE)
    ax3.set_ylim(5, 43)
    ax3.set_title("3. Adaptasi Ambang dari Headroom (Pers. 7–9)  [Ilustrasi Konsep]", fontsize=9.0, fontweight="bold", color=NAVY, loc="left")
    ax3.legend(fontsize=6.9, frameon=True, facecolor=WHITE, edgecolor=BORDER, loc="lower right")
    ax3.grid(ls="--", alpha=0.35)
    ax3.spines["top"].set_visible(False)
    ax3.spines["right"].set_visible(False)

    # Panel 4: SRLG Action Map & Minimal-Change Hash Quantization (N=3)
    ax4 = fig.add_subplot(gs[1, 1])
    ax4.set_xlim(0, 10)
    ax4.set_ylim(0, 5.2)
    ax4.axis("off")
    ax4.set_title("4. Peta Aksi Sadar SRLG & Kuantisasi Minimal (N = 3 Kelompok)", fontsize=9.0, fontweight="bold", color=NAVY, loc="left")

    # Normal row
    ax4.text(0.15, 4.15, "Normal\n(1:1:1)", ha="left", va="center", fontsize=7.6, fontweight="bold", color=NAVY)
    for i, (lbl, fc, ec) in enumerate([("3/0 → FO", GREEN_LIGHT, GREEN), ("3/1 → SL-A", BLUE_LIGHT, BLUE), ("3/2 → SL-B", BLUE_LIGHT, BLUE)]):
        rbox(ax4, 1.85 + i * 2.65, 3.68, 2.35, 0.92, fc=fc, ec=ec, lw=1.3, r=0.14)
        ax4.text(1.85 + i * 2.65 + 1.175, 4.14, lbl, ha="center", va="center", fontsize=7.8, fontweight="bold", color=NAVY)

    # Evacuated SL-A row
    ax4.text(0.15, 2.15, "SL-A Turun\n(2:0:1)", ha="left", va="center", fontsize=7.6, fontweight="bold", color=RED)
    for i, (lbl, fc, ec, tag) in enumerate([
        ("3/0 → FO", GREEN_LIGHT, GREEN, "Tetap"),
        ("3/1 → FO", AMBER_LIGHT, AMBER, "Pindah ke FO\n(bukan SL-B!)"),
        ("3/2 → SL-B", BLUE_LIGHT, BLUE, "Tetap"),
    ]):
        rbox(ax4, 1.85 + i * 2.65, 1.56, 2.35, 1.14, fc=fc, ec=ec, lw=1.5 if i == 1 else 1.2, r=0.14)
        ax4.text(1.85 + i * 2.65 + 1.175, 2.38, lbl, ha="center", va="center", fontsize=7.8, fontweight="bold", color=NAVY)
        ax4.text(1.85 + i * 2.65 + 1.175, 1.90, tag, ha="center", va="center", fontsize=6.5,
                 color="#B45309" if i == 1 else MUTED, fontweight="bold" if i == 1 else "normal", linespacing=1.15)

    arrow(ax4, 1.85 + 2.65 + 1.175, 3.65, 1.85 + 2.65 + 1.175, 2.72, color=AMBER, lw=1.6)
    ax4.text(5.0, 0.58,
             "• Hanya 1 bucket (3/1) diubah di mangle PCC (perubahan minimal)  • Jika FO turun → bagi ke SL-A & SL-B sehat\n• Jika semua jalur dievakuasi → pertahankan bobot nominal (tidak ada alternatif lebih baik)",
             ha="center", va="center", fontsize=6.9, color=SLATE, linespacing=1.35,
             bbox=dict(boxstyle="round,pad=0.35", fc=BG_SOFT, ec=BORDER, lw=0.9))

    plt.savefig(os.path.join(OUT_DIR, "fig_s08_mekanisme.png"), dpi=300, facecolor=WHITE)
    plt.close(fig)


# ==============================================================================
# 8. SLIDE 9: DIAGRAM VARIABEL PENELITIAN (INPUT -> KONTROL -> OUTPUT)
# ==============================================================================
def make_s09_variabel():
    fig, ax = plt.subplots(figsize=(5.5, 4.95), dpi=300)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 9.2)
    ax.axis("off")
    fig.patch.set_facecolor(WHITE)

    ax.text(5.0, 8.88, "Peta Variabel Penelitian (Tabel 7)", ha="center", va="center",
            fontsize=10.0, fontweight="bold", color=NAVY)

    # Box 1: Independent
    rbox(ax, 0.35, 6.45, 9.3, 2.05, fc=BLUE_PALE, ec=BLUE, lw=1.45, r=0.20)
    ax.text(0.65, 8.15, "Variabel Bebas (Kebijakan Rasio)", ha="left", va="center", fontsize=8.8, fontweight="bold", color=BLUE)
    ax.text(0.65, 7.22, "• 4 Level Utama: (A) PCC Statis 1:1:1, (B) k-sampel berturut,\n  (C) CUSUM Simetris, (D) Usulan Ambang Adaptif + SRLG\n• Analisis sensitivitas: rasio asimetri tetap ×2, ×4, ×8",
            ha="left", va="center", fontsize=7.6, color=SLATE, linespacing=1.35)

    # Box 2: Controlled + Observed covariates side by side
    rbox(ax, 0.35, 3.65, 4.50, 2.25, fc=BG_SOFT, ec=SLATE, lw=1.2, r=0.18)
    ax.text(0.60, 5.56, "Variabel Kontrol", ha="left", va="center", fontsize=8.4, fontweight="bold", color=NAVY)
    ax.text(0.60, 4.55, "• Lokasi & interval Δt ≈ 6 dtk\n• M = 2 target ping / WAN\n• N kelompok & durasi sesi\n• Stream probe identik pada\n  replay & shadow mode",
            ha="left", va="center", fontsize=7.3, color=SLATE, linespacing=1.32)

    rbox(ax, 5.15, 3.65, 4.50, 2.25, fc=AMBER_LIGHT, ec=AMBER, lw=1.2, r=0.18)
    ax.text(5.40, 5.56, "Variabel Penyerta (Stratifikasi)", ha="left", va="center", fontsize=8.4, fontweight="bold", color="#B45309")
    ax.text(5.40, 4.55, "• Kondisi cuaca (cerah vs hujan)\n• Beban waktu (sibuk vs normal)\n• Headroom kapasitas aktual\n• Laju koneksi baru (λ)\n  (tidak dimanipulasi di lapangan)",
            ha="left", va="center", fontsize=7.3, color=SLATE, linespacing=1.32)

    # Box 3: Dependent (Outcome metrics)
    rbox(ax, 0.35, 0.35, 9.3, 2.70, fc=GREEN_LIGHT, ec=GREEN, lw=1.55, r=0.20)
    ax.text(0.65, 2.72, "Variabel Terikat (Indikator Evaluasi)", ha="left", va="center", fontsize=8.8, fontweight="bold", color=GREEN)
    # 4 sub-pills inside
    pills = [
        (0.60, 1.55, 4.25, 0.90, "E · Paparan Koneksi", "Porsi koneksi baru yg masuk\nke jalur terdegradasi"),
        (5.15, 1.55, 4.25, 0.90, "U · Kapasitas Tertahan", "Porsi kapasitas jalur sehat\nyang ditahan (evakuasi)"),
        (0.60, 0.52, 4.25, 0.90, "F · Frekuensi Rekonfigurasi", "Jumlah remap/transisi per jam,\ntunda deteksi & alarm palsu"),
        (5.15, 0.52, 4.25, 0.90, "QoS Sisi Klien", "Delay, Jitter, Packet Loss,\ndan Throughput klien uji"),
    ]
    for px, py, pw, ph, pt, pd in pills:
        rbox(ax, px, py, pw, ph, fc=WHITE, ec=GREEN, lw=0.95, r=0.12)
        ax.text(px + 0.16, py + 0.66, pt, ha="left", va="center", fontsize=7.5, fontweight="bold", color=NAVY)
        ax.text(px + 0.16, py + 0.28, pd, ha="left", va="center", fontsize=6.8, color=SLATE, linespacing=1.2)

    arrow(ax, 2.60, 6.45, 2.60, 5.93, color=BLUE, lw=1.5)
    arrow(ax, 7.40, 6.45, 7.40, 5.93, color=BLUE, lw=1.5)
    arrow(ax, 2.60, 3.65, 2.60, 3.08, color=GREEN, lw=1.5)
    arrow(ax, 7.40, 3.65, 7.40, 3.08, color=GREEN, lw=1.5)

    plt.tight_layout(pad=0.05)
    plt.savefig(os.path.join(OUT_DIR, "fig_s09_variabel.png"), dpi=300, facecolor=WHITE)
    plt.close(fig)


# ==============================================================================
# 9. SLIDE 10: PROTOKOL VALIDASI 3 TAHAP + PENGUJIAN TERKENDALI
# ==============================================================================
def make_s10_protokol():
    fig, ax = plt.subplots(figsize=(12.2, 3.25), dpi=300)
    ax.set_xlim(0, 12.6)
    ax.set_ylim(0, 3.45)
    ax.axis("off")
    fig.patch.set_facecolor(WHITE)

    cols = [
        (0.12, 2.90, "Tahap 1 · Replay Offline", BLUE, BLUE_PALE,
         "• Rekaman probe produksi nyata\n• Kalibrasi $q_0$ dari jendela berlabel\n• Semua kebijakan A–E menerima\n  masukan 100% identik (berpasangan)\n• Sapuan kurva pertukaran E–U"),
        (3.26, 3.05, "Tahap 2 · Shadow Mode Produksi", AMBER, AMBER_LIGHT,
         "• Akun read-only (nol risiko klien)\n• Hitung & catat keputusan real-time\n• Evaluasi serentak A–E pada stream\n  probe produksi yang sama\n• Verifikasi keandalan koneksi API-SSL"),
        (6.55, 3.00, "Tahap 2B · Uji Terkendali (Pelengkap)", "#7C3AED", "#F5F3FF",
         "• Jam sepi + injeksi gangguan tc/netem:\n  (1) transien 15 dtk, (2) rain fade,\n  (3) degradasi simultan SL A+B\n• Emulasi headroom sempit (antrean)\n• Ulangi di 2 aktuator: PCC & nftables"),
        (9.79, 2.70, "Tahap 3 · Produksi Aktif", GREEN, GREEN_LIGHT,
         "• Blok waktu berimbang: A vs D\n  (jam sibuk & jam normal)\n• Hak tulis terbatas mangle PCC\n• Saklar rollback seketika\n• Pengukuran QoS sisi klien"),
    ]
    for x0, w0, title, ec, fc, txt in cols:
        rbox(ax, x0, 0.20, w0, 3.05, fc=fc, ec=ec, lw=1.45, r=0.18)
        rbox(ax, x0, 2.72, w0, 0.53, fc=ec, ec=ec, lw=1.0, r=0.14)
        ax.text(x0 + w0/2, 2.98, title, ha="center", va="center", fontsize=8.2, fontweight="bold", color=WHITE)
        ax.text(x0 + 0.16, 1.44, txt, ha="left", va="center", fontsize=7.3, color=SLATE, linespacing=1.42)

    arrow(ax, 3.04, 1.70, 3.24, 1.70, color=SLATE, lw=1.6)
    arrow(ax, 6.33, 1.70, 6.53, 1.70, color=SLATE, lw=1.6)
    arrow(ax, 9.57, 1.70, 9.77, 1.70, color=SLATE, lw=1.6)

    plt.tight_layout(pad=0.05)
    plt.savefig(os.path.join(OUT_DIR, "fig_s10_protokol.png"), dpi=300, facecolor=WHITE)
    plt.close(fig)


# ==============================================================================
# 10. SLIDE 11: ILUSTRASI TARGET PARETO E vs U (BERLABEL BELUM DIUJI)
# ==============================================================================
def make_s11_target_pareto():
    fig, ax = plt.subplots(figsize=(6.35, 4.95), dpi=300)
    fig.patch.set_facecolor(WHITE)

    # Illustrative trade-off curves (strictly labeled as hypothesis illustration!)
    u = np.linspace(0.5, 28, 80)
    e_k = 0.8 + 5.8 * np.exp(-u / 10.5)
    e_sym = 0.45 + 4.9 * np.exp(-u / 7.5)
    e_prop = 0.15 + 3.6 * np.exp(-u / 4.8)

    ax.plot(u, e_k, color=RED, lw=2.0, ls="--", label="Skenario B: k-sampel berturut")
    ax.plot(u, e_sym, color=AMBER, lw=2.1, ls="-.", label="Skenario C: CUSUM simetris")
    ax.plot(u, e_prop, color=GREEN, lw=2.6, label="Skenario D: Usulan (Ambang Adaptif)")

    # Reference points A (Static PCC) and E (FO + failover bound)
    ax.scatter([0.6], [6.6], s=110, color=NAVY, marker="s", zorder=6, label="Skenario A: PCC Statis 1:1:1")
    ax.scatter([26.0], [0.22], s=110, color=MUTED, marker="^", zorder=6, label="Skenario E: FO Utama + Failover (Acuan)")

    # Highlight H1 vertical drop at equivalent U
    u_eq = 7.5
    e_b_pt = 0.8 + 5.8 * np.exp(-u_eq / 10.5)
    e_d_pt = 0.15 + 3.6 * np.exp(-u_eq / 4.8)
    ax.scatter([u_eq, u_eq], [e_b_pt, e_d_pt], s=70, color=[RED, GREEN], zorder=7)
    ax.annotate("", xy=(u_eq, e_d_pt + 0.12), xytext=(u_eq, e_b_pt - 0.12),
                arrowprops=dict(arrowstyle="<->", color=BLUE, lw=1.8))
    ax.text(u_eq + 0.7, (e_b_pt + e_d_pt)/2, "Target H1:\nE lebih rendah\npada U setara\n(+ F lebih rendah)",
            ha="left", va="center", fontsize=7.6, fontweight="bold", color=BLUE,
            bbox=dict(boxstyle="round,pad=0.25", fc=BLUE_PALE, ec=BLUE, lw=0.9))

    # Highlight H2 arrow cleanly from open top-left region toward Skenario D
    ax.annotate("Target H2:\nE turun drastis &\nQoS klien naik", xy=(u_eq - 0.35, e_d_pt + 0.16), xytext=(3.6, 5.75),
                fontsize=7.6, fontweight="bold", color=GREEN,
                bbox=dict(boxstyle="round,pad=0.25", fc=GREEN_LIGHT, ec=GREEN, lw=0.9),
                arrowprops=dict(arrowstyle="-|>", color=GREEN, lw=1.45, connectionstyle="arc3,rad=0.26"))

    # Ideal corner indicator
    ax.text(2.0, 0.48, "Arah Optimal\n(E rendah, U rendah)", fontsize=7.6, fontweight="bold", color=GREEN,
            bbox=dict(boxstyle="round,pad=0.22", fc=WHITE, ec=GREEN, lw=0.9, ls="--"))

    # Explicit academic disclaimer badge
    ax.text(0.98, 0.96, "ILUSTRASI TARGET HIPOTESIS (BELUM DIUJI)", transform=ax.transAxes,
            ha="right", va="top", fontsize=7.3, fontweight="bold", color="#B45309",
            bbox=dict(boxstyle="round,pad=0.28", fc=AMBER_LIGHT, ec=AMBER, lw=1.0))

    ax.set_xlabel("Kapasitas Jalur Sehat yang Tertahan, U (%)  [Ilustratif]", fontsize=8.4, fontweight="bold", color=SLATE)
    ax.set_ylabel("Paparan Koneksi pada Jalur Buruk, E (%)  [Ilustratif]", fontsize=8.4, fontweight="bold", color=SLATE)
    ax.set_xlim(-0.5, 29.5)
    ax.set_ylim(-0.2, 7.5)
    ax.set_title("Kurva Pertukaran E–U: Posisi Target Metode Usulan (D)", fontsize=9.6, fontweight="bold", color=NAVY, loc="left", pad=8)
    ax.grid(ls="--", alpha=0.35, color="#94A3B8")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.legend(fontsize=7.2, frameon=True, facecolor=WHITE, edgecolor=BORDER, loc="center right", bbox_to_anchor=(0.99, 0.62))

    plt.tight_layout(pad=0.4)
    plt.savefig(os.path.join(OUT_DIR, "fig_s11_target_pareto.png"), dpi=300, facecolor=WHITE)
    plt.close(fig)


if __name__ == "__main__":
    extract_unhas_logo()
    make_s01_cover_visual()
    make_s02_topologi_pcc()
    make_s03_empiris()
    make_s05_novelty_diagram()
    make_s06_ndlc_roadmap()
    make_s07_flowchart_dua_loop()
    make_s08_empat_mekanisme()
    make_s09_variabel()
    make_s10_protokol()
    make_s11_target_pareto()
    print("Generated all 300 DPI assets in:", OUT_DIR)
