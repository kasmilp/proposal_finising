# -*- coding: utf-8 -*-
"""Render the novelty/contribution mapping diagrams of `pemetaan_novelty/` to PNG.

Tidak butuh mermaid-cli / graphviz: semua gambar digambar langsung dengan
matplotlib, sehingga hasilnya deterministik dan bisa dibuat ulang di mesin mana
pun yang punya Python + matplotlib. Primitive dan design token disalin dari
`pemetaan_arsitektur/diagram/render_png.py` agar kedua folder tampil seragam.

Run:
    python pemetaan_novelty/diagram/render_png.py

Out (di folder yang sama):
    01_gap_ke_kontribusi.png   celah G1-G8 -> kontribusi K1-K4 (bipartit)
    02_peta_posisi.png         posisi paper terdekat vs wilayah usulan
    03_matriks_kebaruan.png    komponen: sudah ada di literatur vs yang ditambahkan
    04_rantai_bukti.png        K1-K4 -> RQ -> hipotesis -> eksperimen -> metrik
"""
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, Rectangle
from matplotlib import font_manager

BASE = os.path.dirname(os.path.abspath(__file__))

# ---------------------------------------------------------------------------
# Design tokens (sama dengan build_ppt_arsitektur.py / pemetaan_arsitektur)
# ---------------------------------------------------------------------------
NAVY = "#0B1B2B"
INK = "#14263A"
SLATE = "#536579"
MUTED = "#8795A4"
LINE = "#DCE4EC"
PAGE = "#F7F9FB"
WHITE = "#FFFFFF"
TEAL = "#0E8F8F"
TEAL_D = "#0A6E6E"
TEAL_T = "#F1F9F8"
AMBER = "#D98A2B"
AMBER_D = "#A96317"
AMBER_T = "#FDF8F1"
INDIGO = "#4C5FD5"
INDIGO_D = "#3746A8"
INDIGO_T = "#F5F6FE"
RED = "#C65454"
RED_T = "#F9E9E9"
GREEN = "#2E9E6B"
GREEN_D = "#217751"
GREEN_T = "#E8F6EF"

SCALE = 0.56


def pick(cands):
    names = {f.name for f in font_manager.fontManager.ttflist}
    for c in cands:
        if c in names:
            return c
    return "DejaVu Sans"


F = pick(["Segoe UI", "Calibri", "Arial", "DejaVu Sans"])
FB = pick(["Segoe UI Semibold", "Segoe UI", "Calibri", "DejaVu Sans"])


def U(pt):
    """Point -> layout units."""
    return pt / 72.0 / SCALE


def LH(size, factor=1.30):
    return U(size * factor)


# ---------------------------------------------------------------------------
# Primitives
# ---------------------------------------------------------------------------
def canvas(W, H, scale=0.56, bg=PAGE):
    global SCALE
    SCALE = scale
    fig, ax = plt.subplots(figsize=(W * scale, H * scale), dpi=200)
    fig.patch.set_facecolor(bg)
    ax.set_facecolor(bg)
    fig.subplots_adjust(left=0, right=1, top=1, bottom=0)
    ax.set_xlim(0, W)
    ax.set_ylim(0, H)
    ax.axis("off")
    return fig, ax


def save(fig, name):
    out = os.path.join(BASE, name)
    fig.savefig(out, dpi=200, facecolor=fig.get_facecolor())
    plt.close(fig)
    print("wrote", out)


def txt(ax, x, y, s, size=8.5, color=SLATE, ha="left", va="top",
        bold=False, rot=0, z=5, alpha=1.0):
    return ax.text(x, y, s, fontsize=size, color=color, ha=ha, va=va,
                   fontfamily=(FB if bold else F),
                   fontweight="bold" if bold else "normal", rotation=rot,
                   zorder=z, linespacing=1.30, alpha=alpha)


def title(ax, W, y, main, sub=None):
    """Judul + subjudul; y = tepi atas judul."""
    txt(ax, W / 2, y, main, size=15.5, color=NAVY, ha="center", va="top", bold=True)
    y -= LH(15.5) + 0.10
    if sub:
        txt(ax, W / 2, y, sub, size=8.8, color=SLATE, ha="center", va="top")
        y -= LH(8.8)
    return y


def box(ax, x, y, w, h, head="", sub="", accent=TEAL, fill=WHITE,
        hs=9.0, ss=7.0, hcolor=NAVY, pad=0.16, dash=False, lw=1.25,
        strip=True, center=False, z=3):
    r = min(0.10, h * 0.16)
    p = FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=%.3f" % r,
                       facecolor=fill, edgecolor=accent, lw=lw, zorder=z)
    if dash:
        p.set_linestyle((0, (5, 3)))
    ax.add_patch(p)
    if strip:
        ax.add_patch(FancyBboxPatch((x + 0.02, y + h - 0.060), w - 0.04, 0.038,
                                    boxstyle="round,pad=0,rounding_size=0.019",
                                    facecolor=accent, edgecolor="none", zorder=z + 1))

    top = y + h - pad
    if center:
        cx, ha = x + w / 2, "center"
    else:
        cx, ha = x + pad, "left"

    if head:
        txt(ax, cx, top, head, size=hs, color=hcolor, ha=ha, bold=True, z=z + 2)
        top -= LH(hs) + 0.03

    if sub:
        lines = sub if isinstance(sub, list) else sub.split("\n")
        for ln in lines:
            if ln:
                txt(ax, cx, top, ln, size=ss, color=SLATE, ha=ha, z=z + 2)
            top -= LH(ss, 1.24)
    return p


def band(ax, x, y, w, h, label, color=TEAL, fill=WHITE, sub=None, z=1,
         label_pos="top"):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=0.12",
                                facecolor=fill, edgecolor=color, lw=1.2,
                                linestyle=(0, (6, 3)), zorder=z))
    if label_pos == "top":
        txt(ax, x + 0.20, y + h - 0.12, label, size=7.0, color=color, bold=True,
            z=z + 6, va="top")
    else:
        txt(ax, x + 0.20, y + 0.10, label, size=7.0, color=color, bold=True,
            z=z + 6, va="bottom")
    if sub:
        if label_pos == "top":
            txt(ax, x + w - 0.20, y + h - 0.13, sub, size=6.6, color=SLATE,
                ha="right", z=z + 6, va="top")
        else:
            txt(ax, x + w - 0.20, y + 0.10, sub, size=6.6, color=SLATE,
                ha="right", z=z + 6, va="bottom")


def arrow(ax, p1, p2, color=SLATE, lw=1.4, dashed=False, double=False,
          rad=0.0, label=None, lsize=7.0, lcolor=None, loff=(0, 0), z=4,
          ha="center", va="center", alpha=1.0):
    st = "<|-|>" if double else "-|>"
    a = FancyArrowPatch(p1, p2, arrowstyle=st, mutation_scale=10.5, color=color,
                        lw=lw, shrinkA=1.5, shrinkB=1.5, zorder=z, alpha=alpha,
                        connectionstyle="arc3,rad=%s" % rad)
    if dashed:
        a.set_linestyle((0, (4, 3)))
    ax.add_patch(a)
    if label:
        mx = (p1[0] + p2[0]) / 2 + loff[0]
        my = (p1[1] + p2[1]) / 2 + loff[1]
        txt(ax, mx, my, label, size=lsize, color=lcolor or color, ha=ha,
            va=va, z=z + 1, bold=True)
    return a


def legend(ax, x, y, items, gap=0.30, dx=4.2, lsize=6.8):
    """items = [(kind, label, color)]; dx = jarak kolom bila dibagi dua."""
    half = (len(items) + 1) // 2
    for i, (kind, label, color) in enumerate(items):
        col = 0 if i < half else 1
        row = i if i < half else i - half
        xx = x + col * dx
        yy = y - row * gap
        if kind == "dotted":
            ax.plot([xx, xx + 0.45], [yy, yy], color=color, lw=1.5,
                    ls=(0, (1.2, 2.2)), zorder=5)
        elif kind == "dash":
            ax.plot([xx, xx + 0.45], [yy, yy], color=color, lw=1.6,
                    ls=(0, (4, 3)), zorder=5)
        else:
            ax.plot([xx, xx + 0.45], [yy, yy], color=color, lw=1.6, zorder=5)
        txt(ax, xx + 0.56, yy, label, size=lsize, color=SLATE, va="center")


# ---------------------------------------------------------------------------
# 01 — celah G1..G8 -> kontribusi K1..K4 (diagram bipartit)
# ---------------------------------------------------------------------------
def d01():
    W, H = 15.2, 10.6
    fig, ax = canvas(W, H, 0.56)
    title(ax, W, 10.44, "Peta Celah Literatur → Kontribusi Penelitian",
          "8 celah (G1–G8) dari telaah 50 paper 2023–2026 → 4 titik kontribusi (K1–K4)")

    # urutan baris dikelompokkan per bidang literatur
    rows = [
        ("G2", "Ambang QCD dari ARL, bukan konsekuensi keputusan", "P23, P24, P26, P40", TEAL),
        ("G7", "Model konsekuensi keputusan belum memuat umur koneksi", "P38, P39, P40", TEAL),
        ("G1", "Rasio PCC/SD-WAN statis; failover reaktif", "P12, P11, P18, P19, P20", AMBER),
        ("G4", "Kuantisasi hash belum sadar status jalur", "P13, P14, P15, P16", AMBER),
        ("G8", "Evaluasi E/U/F belum jadi standar", "P12, P18, P20", AMBER),
        ("G3", "Histeresis simetris; margin heuristik", "P32, P33, P34, P35", INDIGO),
        ("G5", "SRLG hanya untuk jalur primer/backup", "P21, P48, P49, P50", INDIGO),
        ("G6", "TE LEO di konstelasi, bukan gateway klien", "P45, P46, P47", INDIGO),
    ]
    y0, dy, bh = 8.64, 0.98, 0.80
    centers = [y0 - i * dy for i in range(len(rows))]

    # kolom 1: band bidang literatur (tanpa sub agar label tidak bertabrakan)
    def band_spans(y_top_row, y_bottom_row, label):
        y_top = centers[y_top_row] + bh / 2 + 0.10
        y_bot = centers[y_bottom_row] - bh / 2 - 0.10
        band(ax, 0.55, y_bot, 3.62, y_top - y_bot, label, SLATE, "#FBFCFD",
             label_pos="top")

    band_spans(0, 1, "BIDANG 1 · QCD / CUSUM")
    band_spans(2, 4, "BIDANG 2 · PCC / HASH / SD-WAN")
    band_spans(5, 7, "BIDANG 3 · SRLG / HISTERESIS / LEO")

    # kolom 2: kotak celah
    gx, gw = 4.45, 6.35
    for (gid, desc, papers, col), cy in zip(rows, centers):
        box(ax, gx, cy - bh / 2, gw, bh, "%s · %s" % (gid, desc),
            "bukti: %s" % papers, col, WHITE, 7.8, 6.4)

    # kolom 3: kontribusi (posisi digeser rata-rata baris celah sumbernya)
    ks = [
        ("K2", "K2 — ambang adaptif",
         ["h↓/h↑ dari konsekuensi keputusan", "dan headroom H · ADR-04"], 6.76),
        ("K1", "K1 — komitmen per-koneksi",
         ["konsekuensi = f(λ, w, L, G)", "netral-vendor · jembatan K2"], 5.36),
        ("K3", "K3 — SRLG + minimal-remap",
         ["status → bobot hash, F rendah", "ADR-05 + ADR-06"], 3.96),
        ("K4", "K4 — validasi FO+LEO",
         ["replay → testbed → shadow", "→ produksi · E, U, F, QoS"], 2.56),
    ]
    kx, kw, kh = 11.80, 3.05, 1.25
    kcol = {"K1": TEAL, "K2": AMBER, "K3": INDIGO, "K4": GREEN}
    kfill = {"K1": TEAL_T, "K2": AMBER_T, "K3": INDIGO_T, "K4": GREEN_T}
    kx_c = {}
    for kid, head, subs, cy in ks:
        box(ax, kx, cy - kh / 2, kw, kh, head, subs,
            kcol[kid], kfill[kid], 7.4, 6.4)
        kx_c[kid] = cy

    # kolom header
    txt(ax, 0.55, 9.46, "BIDANG", size=7.4, color=SLATE, bold=True)
    txt(ax, 4.45, 9.46, "CELAH LITERATUR (G)", size=7.4, color=SLATE, bold=True)
    txt(ax, 11.80, 9.46, "KONTRIBUSI (K)", size=7.4, color=SLATE, bold=True)

    # panah bipartit: celah -> kontribusi
    links = {
        "G1": ["K1", "K2"], "G2": ["K2"], "G3": ["K2"], "G4": ["K3"],
        "G5": ["K3"], "G6": ["K1", "K4"], "G7": ["K1", "K2"], "G8": ["K4"],
    }
    row_y = {r[0]: c for r, c in zip(rows, centers)}
    for gid, targets in links.items():
        for t in targets:
            arrow(ax, (gx + gw, row_y[gid]), (kx, kx_c[t]),
                  color=kcol[t], lw=1.0, alpha=0.75, rad=0.12)

    # legenda + peringkat defensible
    legend(ax, 0.60, 1.05, [
        ("solid", "K1 model komitmen per-koneksi (jembatan)", TEAL),
        ("solid", "K2 ambang adaptif — paling defensible", AMBER),
        ("solid", "K3 SRLG + minimal-remap — kuat kedua", INDIGO),
        ("solid", "K4 validasi empiris FO+LEO (satu situs)", GREEN),
    ], gap=0.30, dx=5.6)
    txt(ax, 11.80, 1.32, "Peringkat defensible:", size=7.0, color=SLATE, bold=True)
    txt(ax, 11.80, 1.04, "K2 > K3 > K1 > K4", size=9.0, color=AMBER_D, bold=True)
    txt(ax, 11.80, 0.74, "sumber: catatan/01_MATRIKS_GAP.md", size=6.3, color=MUTED)
    save(fig, "01_gap_ke_kontribusi.png")


# ---------------------------------------------------------------------------
# 02 — peta posisi: granularitas keputusan x dasar ambang
# ---------------------------------------------------------------------------
def d02():
    W, H = 14.4, 9.8
    fig, ax = canvas(W, H, 0.56)
    title(ax, W, 9.58, "Peta Posisi Penelitian — Literatur Terdekat vs Wilayah Usulan",
          "Pemetaan 50 publikasi (2023–2026) menurut granularitas keputusan dan dasar penentuan ambang/margin")

    x0, x1 = 1.85, 13.65
    y0, y1 = 3.10, 8.20

    # bingkai + grid
    ax.add_patch(Rectangle((x0, y0), x1 - x0, y1 - y0, facecolor=WHITE,
                           edgecolor=LINE, lw=1.1, zorder=1))
    xm, ym = (x0 + x1) / 2, (y0 + y1) / 2
    # sorot lembut kuadran kanan-atas yang kosong
    ax.add_patch(Rectangle((xm, ym), x1 - xm, y1 - ym, facecolor="#F5FBF8",
                           edgecolor="none", zorder=1.5))
    ax.plot([xm, xm], [y0, y1], color="#B8C7D6", lw=1.1, ls=(0, (4, 4)), zorder=2)
    ax.plot([x0, x1], [ym, ym], color="#B8C7D6", lw=1.1, ls=(0, (4, 4)), zorder=2)

    # label kuadran (4 sudut dalam)
    txt(ax, x0 + 0.16, y1 - 0.12, "Berbasis biaya/konsekuensi, bukan rasio hash per-koneksi",
        size=6.4, color=MUTED, z=3)
    txt(ax, x1 - 0.16, y1 - 0.12, "Belum ditemukan pada 50 publikasi (2023–2026) yang ditelaah",
        size=6.3, color=GREEN_D, ha="right", bold=True, z=3)
    txt(ax, x0 + 0.16, y0 + 0.12, "Pemilihan jalur/situs kasar + ambang heuristik/statis",
        size=6.4, color=MUTED, va="bottom", z=3)
    txt(ax, x1 - 0.16, y0 + 0.12, "Granular / sekuensial, tanpa konsekuensi koneksi & headroom",
        size=6.4, color=MUTED, ha="right", va="bottom", z=3)

    # sumbu
    arrow(ax, (x0, y0), (x1, y0), color=SLATE, lw=1.35)
    arrow(ax, (x0, y0), (x0, y1), color=SLATE, lw=1.35)
    txt(ax, (x0 + x1) / 2, y0 - 0.34, "GRANULARITAS KEPUTUSAN  →",
        size=7.8, color=INK, ha="center", bold=True)
    txt(ax, x0, y0 - 0.62, "situs / overlay / per-paket / primer–backup",
        size=6.6, color=MUTED)
    txt(ax, x1, y0 - 0.62, "rasio hash per-koneksi (remap minimal)",
        size=6.6, color=MUTED, ha="right")
    txt(ax, x0 - 0.44, (y0 + y1) / 2, "DASAR AMBANG / MARGIN  →",
        size=7.8, color=INK, ha="center", bold=True, rot=90)
    txt(ax, x0 - 0.86, y0 + 0.12, "heuristik / ARL tetap", size=6.5, color=MUTED,
        rot=90, va="bottom")
    txt(ax, x0 - 0.86, y1 - 0.12, "konsekuensi + headroom", size=6.5, color=MUTED,
        rot=90, va="top")

    def P(dx, dy):
        return (x0 + dx / 4.0 * (x1 - x0), y0 + dy / 4.0 * (y1 - y0))

    # wilayah usulan — mengisi kuadran kanan-atas yang kosong
    ux0, uy0 = P(2.16, 2.34)
    ux1, uy1 = P(3.88, 3.56)
    ax.add_patch(FancyBboxPatch((ux0, uy0), ux1 - ux0, uy1 - uy0,
                                boxstyle="round,pad=0,rounding_size=0.10",
                                facecolor=GREEN_T, edgecolor=GREEN, lw=1.6,
                                linestyle=(0, (6, 3)), zorder=3))
    ucx = (ux0 + ux1) / 2
    txt(ax, ucx, uy1 - 0.22, "WILAYAH USULAN (K1–K4)", size=8.2,
        color=GREEN_D, ha="center", bold=True, z=6)
    txt(ax, ucx, uy1 - 0.56, "Ambang adaptif dari komitmen per-koneksi + headroom",
        size=6.4, color=INK, ha="center", bold=True, z=6)
    txt(ax, ucx, uy1 - 0.86, "→ Diterjemahkan ke rasio hash sadar-SRLG (remap minimal)",
        size=6.2, color=SLATE, ha="center", z=6)
    txt(ax, ucx, uy1 - 1.14, "Studi kasus: Multi-WAN FO + 2 Starlink (PCC & nftables)",
        size=6.1, color=GREEN_D, ha="center", z=6)

    # titik literatur — label self-explanatory (tanpa kode internal Pxx!)
    # (judul singkat, sitasi penulis, dx, dy, warna, posisi label)
    pts = [
        # Kuadran kiri-bawah (3 baris staggered — jarak lega, bebas tabrakan)
        ("PCC Statis MikroTik", "Amalia et al. (2023)", 0.54, 0.34, MUTED, "up"),
        ("SD-WAN / RL Overlay", "Botta (2024); Cruvellier (2025)", 1.50, 0.34, AMBER, "up"),
        ("Rute SRLG Primer–Backup", "Bérczi-Kovács; Matsuura (2024)", 0.54, 0.96, INDIGO, "up"),
        ("Histeresis Handover LEO", "Eydian et al. (2025) · margin tetap", 1.50, 0.96, INDIGO, "up"),
        ("Load Balancing Konstelasi LEO", "Ju (2025); Kim (2026)", 1.04, 1.88, INDIGO, "down"),
        # Kuadran kiri-atas (berbasis konsekuensi/biaya, bukan rasio hash per-koneksi)
        ("Desain Ekonomi Control Chart", "Shojaee et al. (2024) · domain QC", 0.68, 3.38, AMBER, "down"),
        ("Cost-Aware Multipath", "Pieskä; Amend & Rakocevic (2024)", 1.44, 2.54, AMBER, "up"),
        # Kuadran kanan-bawah (granular/sekuensial, tapi ambang ARL/kapasitas server)
        ("Deteksi Sekuensial QCD / CUSUM", "Xie (2023); Sun & Zou (2024) · ARL", 2.68, 1.44, TEAL, "up"),
        ("Quantized / Consistent Hashing", "Levi & Keslassy (2023); Dong (2024)", 3.32, 0.64, TEAL, "up"),
    ]
    for name, cite, dx, dy, col, pos in pts:
        px, py = P(dx, dy)
        ax.plot([px], [py], marker="o", markersize=7.8, color=col,
                markerfacecolor=WHITE, markeredgewidth=2.0, zorder=6)
        if pos == "up":
            txt(ax, px, py + 0.50, name, size=6.6, color=col, ha="center", bold=True, z=7)
            txt(ax, px, py + 0.28, cite, size=5.7, color=SLATE, ha="center", z=7)
        else:
            txt(ax, px, py - 0.19, name, size=6.6, color=col, ha="center", bold=True, z=7)
            txt(ax, px, py - 0.40, cite, size=5.7, color=SLATE, ha="center", z=7)

    # ringkasan 4 kelompok warna di bagian bawah (ringkas, bebas tumpang tindih)
    txt(ax, x0, 2.12, "Ringkasan posisi kelompok literatur (mengapa belum mencapai wilayah usulan):",
        size=7.2, color=INK, bold=True)
    legend_rows = [
        ("PCC Praktis: rasio & failover statis di awal (buta degradasi).", MUTED),
        ("SRLG, LEO, & Histeresis: primer–backup, konstelasi, atau margin tetap.", INDIGO),
        ("SD-WAN, Multipath, & QC: overlay, per-paket, atau bukan jaringan.", AMBER),
        ("QCD/CUSUM & Hashing: ambang dari ARL atau bobot kapasitas server.", TEAL),
    ]
    for i, (label, col) in enumerate(legend_rows):
        col_idx = i % 2
        row_idx = i // 2
        cxx = x0 + 0.06 + col_idx * 6.00
        yy = 1.72 - row_idx * 0.40
        ax.plot([cxx, cxx + 0.30], [yy, yy], color=col, lw=2.4, zorder=5)
        txt(ax, cxx + 0.42, yy, label, size=6.3, color=SLATE, va="center")

    # kesimpulan tegas di paling bawah
    ax.add_patch(FancyBboxPatch((x0, 0.34), x1 - x0, 0.62,
                                boxstyle="round,pad=0,rounding_size=0.06",
                                facecolor=GREEN_T, edgecolor=GREEN, lw=1.0, zorder=2))
    txt(ax, (x0 + x1) / 2, 0.78,
        "Celah Integrasi Terukur (50 publikasi 2023–2026): sepanjang penelusuran penulis, belum ditemukan studi yang menurunkan ambang",
        size=6.8, color=GREEN_D, ha="center", bold=True, z=5)
    txt(ax, (x0 + x1) / 2, 0.54,
        "asimetris dari konsekuensi komitmen per-koneksi + headroom, lalu menerjemahkannya ke rasio hash per-koneksi sadar-SRLG.",
        size=6.8, color=GREEN_D, ha="center", bold=True, z=5)
    save(fig, "02_peta_posisi.png")


# ---------------------------------------------------------------------------
# 03 — matriks kebaruan: sudah ada vs yang ditambahkan
# ---------------------------------------------------------------------------
def d03():
    W, H = 15.8, 8.6
    fig, ax = canvas(W, H, 0.56)
    title(ax, W, 8.38, "Matriks Kebaruan per Komponen",
          "Setiap bagian algoritma: apa yang sudah ada di literatur, dan apa yang benar-benar ditambahkan")

    cols = [
        ("KOMPONEN", 0.55, 2.35),
        ("SUDAH ADA DI LITERATUR", 3.05, 4.35),
        ("YANG DITAMBAHKAN (USULAN)", 7.55, 4.95),
        ("TITIK DI ARSITEKTUR", 12.65, 2.60),
    ]
    hy, hh = 7.05, 0.52
    for label, cx, cw in cols:
        col = GREEN_D if "DITAMBAHKAN" in label else SLATE
        ax.add_patch(FancyBboxPatch((cx, hy), cw, hh,
                                    boxstyle="round,pad=0,rounding_size=0.06",
                                    facecolor="#EDF1F6", edgecolor=LINE,
                                    lw=1.0, zorder=3))
        txt(ax, cx + 0.14, hy + hh - 0.14, label, size=7.4, color=col,
            bold=True, z=5)

    rows = [
        ("CUSUM",
         "Ya — deteksi optimal di bawah ARL", "paper: P23, P24, P26",
         ["Dipakai untuk pembagian beban multi-WAN per-koneksi;",
          "dua arah S↓/S↑"],
         "C4 · ADR-03"),
        ("Histeresis asimetris",
         "Ya — handover LEO; margin tetap", "paper: P32, P33, P34",
         ["Asimetri h↓ vs h↑ diturunkan dari konsekuensi keputusan",
          "+ headroom, bukan parameter tetap"],
         "C5 · ADR-04"),
        ("Model konsekuensi keputusan",
         "Ada di quality control / SD-WAN", "paper: P39, P40, P19",
         ["Memuat komitmen per-koneksi λ, w, L, G —",
          "bukan hanya batasan alarm palsu (ARL)"],
         "C5 + loop lambat"),
        ("SRLG",
         "Ada — jalur disjoint primer/backup", "paper: P48, P49, P50",
         ["Diterapkan pada peta aksi bobot hash:",
          "porsi Starlink dievakuasi → FO"],
         "C6 · ADR-05"),
        ("Kuantisasi hash",
         "Ada — consistent/quantized hashing", "paper: P13, P14, P16",
         ["Digabung dengan status jalur + minimal-",
          "remap → frekuensi rekonfigurasi rendah"],
         "C7 · ADR-06"),
    ]
    ry, rh, rgap = 6.00, 0.95, 0.13
    for i, (comp, have, refs, added, anchor) in enumerate(rows):
        yy = ry - i * (rh + rgap)
        box(ax, 0.55, yy, 2.35, rh, comp, "", TEAL, TEAL_T, 8.0, 6.5,
            strip=False)
        box(ax, 3.05, yy, 4.35, rh, have, refs, MUTED, "#FBFCFD", 7.4, 6.3,
            strip=False)
        box(ax, 7.55, yy, 4.95, rh, "", added, GREEN, GREEN_T, 7.8, 7.0,
            strip=False, lw=1.5)
        box(ax, 12.65, yy, 2.60, rh, anchor, "", INDIGO, INDIGO_T, 7.8, 6.3,
            strip=False)

    txt(ax, 0.55, 0.78,
        "Klaim aman: bukan «PCC/CUSUM/histeresis baru», melainkan penurunan asimetri ambang "
        "dari konsekuensi komitmen per-koneksi + headroom,",
        size=7.6, color=GREEN_D, bold=True)
    txt(ax, 0.55, 0.48,
        "lalu diterjemahkan ke rasio hash yang sadar SRLG dan meminimalkan perubahan pemetaan.",
        size=7.6, color=GREEN_D, bold=True)
    txt(ax, 0.55, 0.18, "sumber: pembelajaran_proposal/05_ALGORITMA_DIKEMBANGKAN.md · "
        "review_jurnal_2023_2026/00_RINGKASAN_REVIEW.md §5", size=6.3, color=MUTED)
    save(fig, "03_matriks_kebaruan.png")


# ---------------------------------------------------------------------------
# 04 — rantai bukti: K -> RQ -> hipotesis -> eksperimen -> metrik
# ---------------------------------------------------------------------------
def d04():
    W, H = 15.8, 10.2
    fig, ax = canvas(W, H, 0.56)
    title(ax, W, 9.98, "Rantai Bukti — Kontribusi → RQ → Hipotesis → Eksperimen → Metrik",
          "Setiap kontribusi punya jalur verifikasi; tidak ada klaim tanpa uji")

    cols = [
        ("TITIK", 0.50, 1.45),
        ("RUMUSAN MASALAH (RQ)", 2.15, 4.05),
        ("HIPOTESIS", 6.40, 1.55),
        ("EKSPERIMEN", 8.15, 3.25),
        ("METRIK · INDIKATOR", 11.60, 3.70),
    ]
    hy, hh = 8.65, 0.50
    for label, cx, cw in cols:
        ax.add_patch(FancyBboxPatch((cx, hy), cw, hh,
                                    boxstyle="round,pad=0,rounding_size=0.06",
                                    facecolor="#EDF1F6", edgecolor=LINE,
                                    lw=1.0, zorder=3))
        txt(ax, cx + 0.13, hy + hh - 0.14, label, size=7.3, color=SLATE,
            bold=True, z=5)

    rows = [
        ("K1", TEAL, TEAL_T,
         ["Bagaimana memodelkan komitmen per-koneksi",
          "dan aktuator hash terkuantisasi secara",
          "netral-vendor?"],
         "H1 / H2",
         ["Replay + testbed;", "uji sensitivitas L"],
         ["metrik: E_new, E_traffic",
          "indikator: model konsekuensi keputusan",
          "mem-prediksi asimetri"]),
        ("K2", AMBER, AMBER_T,
         ["Bagaimana menurunkan ambang evakuasi/",
          "pemulihan asimetris dari konsekuensi, tunda,",
          "dan headroom?"],
         "H1",
         ["E–U frontier (R2);", "banding oracle;", "strata headroom H"],
         ["metrik: E pada U setara; cost regret",
          "indikator: h* mendekati oracle;",
          "asimetri mengecil saat H menipis"]),
        ("K3", INDIGO, INDIGO_T,
         ["Bagaimana memetakan status jalur ke rasio",
          "hash dengan batasan SRLG dan perubahan",
          "minimal?"],
         "H1b",
         ["Ablasi A6/A7 (R7);", "sapuan nilai N"],
         ["metrik: F_map, quantization error",
          "indikator: F lebih rendah pada",
          "E/U setara"]),
        ("K4", GREEN, GREEN_T,
         ["Apakah lapisan usulan menurunkan E/F dan",
          "memperbaiki QoS sisi klien?"],
         "H1 / H2",
         ["Produksi A vs D;", "replay;", "testbed + shadow"],
         ["metrik: E, U, F, QoS, ARL",
          "indikator: E/F lebih rendah;",
          "QoS klien lebih baik"]),
    ]
    ry, rh, rgap = 6.95, 1.42, 0.18
    for i, (kid, col, tint, rq, hyp, exps, mets) in enumerate(rows):
        yy = ry - i * (rh + rgap)
        box(ax, 0.50, yy, 1.45, rh, kid, ["kontribusi"], col, tint, 10.5, 6.4,
            center=True)
        box(ax, 2.15, yy, 4.05, rh, "", rq, col, WHITE, 9.0, 7.0, strip=False)
        box(ax, 6.40, yy, 1.55, rh, hyp, "", AMBER_D, AMBER_T, 8.6, 6.4,
            center=True)
        box(ax, 8.15, yy, 3.25, rh, "", exps, col, WHITE, 9.0, 6.6, strip=False)
        box(ax, 11.60, yy, 3.70, rh, "", mets, col, tint, 9.0, 6.5, strip=False)
        for x_from, x_to in [(1.95, 2.15), (6.20, 6.40), (7.95, 8.15),
                             (11.40, 11.60)]:
            arrow(ax, (x_from, yy + rh / 2), (x_to, yy + rh / 2), color=col, lw=1.1)

    # catatan bawah
    box(ax, 0.50, 0.48, 14.80, 1.45, "Aturan rantai bukti", [
        "• Setiap baris kontribusi wajib punya kolom uji — klaim tanpa eksperimen tidak masuk laporan.",
        "• A0–A7 (ablation) memisahkan K2 dari K3; tanpa itu keduanya tidak terpisahkan (catatan R7).",
        "• Definisi formal E, U, F mendahului hipotesis (R1);",
        "  frontier E–U menggantikan «U setara» tunggal (R2).",
    ], NAVY, "#EEF2F6", 8.0, 6.4)
    txt(ax, 0.50, 0.22, "sumber: review_jurnal_2023_2026/catatan/07_DRAFT_KONTRIBUSI.md · "
        "catatan/03_REVISI_YANG_DISARANKAN.md", size=6.3, color=MUTED)
    save(fig, "04_rantai_bukti.png")


def main():
    d01()
    d02()
    d03()
    d04()


if __name__ == "__main__":
    main()