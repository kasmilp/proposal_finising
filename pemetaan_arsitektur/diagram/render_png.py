# -*- coding: utf-8 -*-
"""Render the architecture diagrams of `pemetaan_arsitektur/` to PNG.

Tidak butuh mermaid-cli / graphviz: semua gambar digambar langsung dengan
matplotlib, sehingga hasilnya deterministik dan bisa dibuat ulang di mesin mana
pun yang punya Python + matplotlib.

Run:
    python pemetaan_arsitektur/diagram/render_png.py

Out (di folder yang sama):
    01_konteks.png           C4 level 1
    02_container.png         C4 level 2
    03_alur_cepat.png        sekuens satu siklus
    04_state_jalur.png       state machine status jalur
    05_deployment.png        segmen, alamat, penempatan
    06_dua_loop.png          loop cepat vs loop lambat
    arsitektur_sistem.png    konversi dari SVG rujukan
    alur_algoritma.png       konversi dari SVG rujukan
"""
import os
import re

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, Rectangle
from matplotlib import font_manager

BASE = os.path.dirname(os.path.abspath(__file__))

# ---------------------------------------------------------------------------
# Design tokens (sama dengan build_ppt_arsitektur.py)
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
    """Judul + subjudul; y = tepi atas judul. Mengembalikan y dasar berikutnya."""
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


def box_h(hs=9.0, n_sub=1, ss=7.0, pad=0.16):
    return pad + LH(hs) + 0.03 + n_sub * LH(ss, 1.24) + pad * 0.55


def band(ax, x, y, w, h, label, color=TEAL, fill=WHITE, sub=None, z=1,
         label_pos="top"):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=0.12",
                                facecolor=fill, edgecolor=color, lw=1.2,
                                linestyle=(0, (6, 3)), zorder=z))
    if label_pos == "top":
        txt(ax, x + 0.20, y + h - 0.12, label, size=7.2, color=color, bold=True,
            z=z + 6, va="top")
    else:
        txt(ax, x + 0.20, y + 0.10, label, size=7.2, color=color, bold=True,
            z=z + 6, va="bottom")
    if sub:
        if label_pos == "top":
            txt(ax, x + w - 0.20, y + h - 0.13, sub, size=6.8, color=SLATE,
                ha="right", z=z + 6, va="top")
        else:
            txt(ax, x + w - 0.20, y + 0.10, sub, size=6.8, color=SLATE,
                ha="right", z=z + 6, va="bottom")


def arrow(ax, p1, p2, color=SLATE, lw=1.4, dashed=False, double=False,
          rad=0.0, label=None, lsize=7.0, lcolor=None, loff=(0, 0), z=4,
          ha="center", va="center"):
    st = "<|-|>" if double else "-|>"
    a = FancyArrowPatch(p1, p2, arrowstyle=st, mutation_scale=10.5, color=color,
                        lw=lw, shrinkA=1.5, shrinkB=1.5, zorder=z,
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


def elbow(ax, pts, color=SLATE, lw=1.3, dashed=False, head=True, z=4):
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    ax.plot(xs, ys, color=color, lw=lw, zorder=z,
            ls=(0, (4, 3)) if dashed else "-",
            solid_capstyle="round", solid_joinstyle="round")
    if head:
        ax.annotate("", xy=pts[-1], xytext=pts[-2],
                    arrowprops=dict(arrowstyle="-|>", color=color, lw=lw,
                                    mutation_scale=10.5, shrinkA=0, shrinkB=2),
                    zorder=z + 1)


def legend(ax, x, y, items, gap=0.30):
    for i, (kind, label, color) in enumerate(items):
        yy = y - i * gap
        if kind == "dotted":
            ax.plot([x, x + 0.45], [yy, yy], color=color, lw=1.5,
                    ls=(0, (1.2, 2.2)), zorder=5)
        elif kind == "dash":
            ax.plot([x, x + 0.45], [yy, yy], color=color, lw=1.6,
                    ls=(0, (4, 3)), zorder=5)
        else:
            ax.plot([x, x + 0.45], [yy, yy], color=color, lw=1.6, zorder=5)
        txt(ax, x + 0.56, yy, label, size=7.0, color=SLATE, va="center")


# ---------------------------------------------------------------------------
# 01 — C4 level 1: konteks
# ---------------------------------------------------------------------------
def d01():
    W, H = 14.0, 9.6
    fig, ax = canvas(W, H, 0.56)
    title(ax, W, 9.38, "Peta Konteks Sistem — C4 Level 1",
          "Tiga jalur WAN, satu router eksekutor, satu kontroler eksternal")

    band(ax, 0.85, 6.82, 12.30, 1.72, "JALUR EKSTERNAL",
         INDIGO, "#FBFCFE", "probe M target per WAN")
    box(ax, 1.10, 7.02, 3.55, 0.95, "IndiHome — FO", "WAN1 · latensi rendah",
        TEAL, TEAL_T, 9.2, 6.9)
    box(ax, 5.22, 7.02, 3.55, 0.95, "Starlink A — LEO", "WAN2 · dinamis",
        AMBER, AMBER_T, 9.2, 6.9)
    box(ax, 9.35, 7.02, 3.55, 0.95, "Starlink B — LEO", "WAN3 · dinamis",
        AMBER, AMBER_T, 9.2, 6.9)

    rb = (4.15, 4.45, 5.70, 1.45)
    box(ax, *rb, "Router MikroTik produksi",
        ["PCC + mangle + routing-mark", "NAT / conntrack · data plane"],
        NAVY, "#EEF2F6", 9.8, 7.1)

    ax.plot([2.87, 10.85], [6.42, 6.42], color=SLATE, lw=1.3, zorder=4)
    for xx in (2.87, 7.00, 10.85):
        ax.plot([xx, xx], [7.02, 6.42], color=SLATE, lw=1.3, zorder=4)
    for xx in (5.10, 7.00, 8.90):
        arrow(ax, (xx, 6.42), (xx, rb[1] + rb[3]), color=SLATE)
    # probe: paralel, bergeser sedikit agar tidak menimpa panah data
    for xx in (5.10, 7.00, 8.90):
        ax.plot([xx + 0.13, xx + 0.13], [6.37, 5.93], color=INDIGO, lw=1.1,
                ls=(0, (1.2, 2.2)), zorder=4)

    box(ax, 0.85, 3.68, 2.55, 0.90, "Switch client", "LAN pelanggan",
        TEAL, TEAL_T, 8.6, 6.8)
    box(ax, 0.85, 2.40, 2.55, 0.90, "Pelanggan", "RT/RW Net",
        TEAL, TEAL_T, 8.6, 6.8)
    elbow(ax, [(4.15, 4.92), (3.70, 4.92), (3.70, 4.13), (3.40, 4.13)], color=TEAL)
    arrow(ax, (2.125, 3.68), (2.125, 3.30), color=TEAL)

    box(ax, 0.85, 1.20, 2.55, 0.95, "Gateway uji", "MikroTik ke-2 / nftables",
        AMBER, AMBER_T, 8.6, 6.4, dash=True)
    box(ax, 0.85, 0.10, 2.55, 0.90, "Klien uji", "ping · iperf3 · speedtest",
        AMBER, AMBER_T, 8.6, 6.4, dash=True)
    elbow(ax, [(4.15, 4.70), (3.55, 4.70), (3.55, 1.68), (3.40, 1.68)],
          color=AMBER, dashed=True)
    arrow(ax, (2.125, 1.20), (2.125, 1.00), color=AMBER, dashed=True)

    box(ax, 7.55, 2.20, 6.05, 2.00, "Server Kontroler",
        ["sensing · CUSUM · ambang sadar biaya",
         "peta aksi SRLG · kuantisasi Q_N",
         "audit E / U / F · store"],
        INDIGO, INDIGO_T, 9.8, 7.1)
    box(ax, 7.55, 0.75, 6.05, 0.95, "Operator jaringan",
        "dashboard · pause · rollback", INDIGO, WHITE, 9.0, 6.9)

    arrow(ax, (10.55, 4.55), (10.55, 4.20), color=NAVY, double=True,
          label="REST API", loff=(0.82, 0.0))
    arrow(ax, (10.55, 2.20), (10.55, 1.70), color=INDIGO, double=True)

    legend(ax, 0.90, 6.14, [
        ("solid", "trafik data produksi", TEAL),
        ("dash", "jalur uji / port cadangan", AMBER),
        ("dotted", "probe keluar per WAN", INDIGO),
    ], gap=0.27)
    save(fig, "01_konteks.png")


# ---------------------------------------------------------------------------
# 02 — C4 level 2: container
# ---------------------------------------------------------------------------
def d02():
    W, H = 15.4, 10.6
    fig, ax = canvas(W, H, 0.48)
    title(ax, W, 10.36, "Peta Container — C4 Level 2",
          "Empat belas komponen, satu alur keputusan, satu penulis")

    ax.add_patch(FancyBboxPatch((0.30, 1.28), 10.90, 7.75,
                                boxstyle="round,pad=0,rounding_size=0.14",
                                facecolor=WHITE, edgecolor=LINE, lw=1.2, zorder=0))
    txt(ax, 0.58, 8.80, "SERVER KONTROLER", size=8.4, color=INDIGO_D, bold=True)
    txt(ax, 0.58, 8.52, "Ubuntu 22.04 · Python 3.11.9 · satu proses penulis keputusan",
        size=7.0, color=SLATE)

    bw, bh = 2.34, 1.24
    xs = [0.58, 3.12, 5.66, 8.20]
    r1, r2, r3, r4 = 6.98, 5.02, 3.18, 1.76

    row1 = [("C1 Scheduler", "Δt · cycle_k", TEAL, TEAL_T),
            ("C2 Probe runner", "M target per jalur", TEAL, TEAL_T),
            ("C3 Observation", "pola y → LLR", TEAL, TEAL_T),
            ("C4 CUSUM", "S↓ / S↑", TEAL, TEAL_T)]
    for (t, s, c, f), x in zip(row1, xs):
        box(ax, x, r1, bw, bh, t, s, c, f, 8.5, 6.8)

    row2 = [("C5 Threshold", "h↓/h↑ = f(biaya, H)", AMBER, AMBER_T),
            ("C6 Action mapper", "status → bobot (SRLG)", AMBER, AMBER_T),
            ("C7 Quantizer", "N bucket · remap min", AMBER, AMBER_T),
            ("C8 Safety", "invarian S1–S7", RED, RED_T)]
    for (t, s, c, f), x in zip(row2, xs):
        box(ax, x, r2, bw, bh, t, s, c, f, 8.5, 6.4)

    box(ax, 8.20, r3, bw, bh, "C9 Actuator", "RouterOS REST / nftables",
        NAVY, "#EEF2F6", 8.5, 6.4)
    box(ax, 0.58, r3, 7.30, bh, "C10 Store — SQLite WAL",
        ["probe_sample · cusum_state · threshold_history",
         "bucket_map_history · decision_log · metrics_hourly"],
        INDIGO, INDIGO_T, 8.6, 6.7)

    row4 = [("C11 Slow loop", "λ · L · G · H", AMBER, AMBER_T),
            ("C12 Audit", "E · U · F", GREEN, GREEN_T),
            ("C14 Config", "validasi + versi", INDIGO, INDIGO_T),
            ("C13 Ops API", "status · pause", INDIGO, INDIGO_T)]
    for (t, s, c, f), x in zip(row4, xs):
        box(ax, x, r4, bw, 1.06, t, s, c, f, 8.2, 6.6)

    yh = r1 + bh / 2
    for i in range(3):
        arrow(ax, (xs[i] + bw, yh), (xs[i + 1], yh), color=TEAL)

    elbow(ax, [(9.37, r1), (9.37, 6.62), (1.75, 6.62), (1.75, r2 + bh)],
          color=AMBER)
    txt(ax, 5.55, 6.68, "bila transisi status", size=6.8, color=AMBER_D,
        ha="center", va="bottom", bold=True)

    yh2 = r2 + bh / 2
    for i in range(3):
        arrow(ax, (xs[i] + bw, yh2), (xs[i + 1], yh2), color=AMBER)
    arrow(ax, (9.37, r2), (9.37, r3 + bh), color=NAVY)
    txt(ax, 9.24, r2 - 0.42, "izin", size=6.4, color=NAVY, ha="right", bold=True)

    arrow(ax, (4.45, r2), (4.45, r3 + bh), color=INDIGO, dashed=True, double=True)
    arrow(ax, (6.95, r2), (6.95, r3 + bh), color=INDIGO, dashed=True, double=True)
    txt(ax, 4.33, 4.42, "state", size=6.3, color=INDIGO_D, ha="right", bold=True,
        va="bottom")

    for x in (1.75, 4.29, 6.83):
        arrow(ax, (x, r3), (x, r4 + 1.06), color=INDIGO, dashed=True, double=True)

    # komponen luar
    box(ax, 11.62, 5.02, 3.42, 1.24, "Router produksi", "PCC · mangle · route",
        NAVY, "#EEF2F6", 8.5, 6.7)
    box(ax, 11.62, 3.05, 3.42, 1.24, "Dashboard operator", "LAN only · read-mostly",
        INDIGO, INDIGO_T, 8.5, 6.5)

    elbow(ax, [(10.54, 3.80), (11.15, 3.80), (11.15, 5.64), (11.62, 5.64)],
          color=TEAL)
    txt(ax, 11.38, 4.86, "tulis + baca-balik", size=6.0, color=TEAL_D,
        bold=True, rot=90, ha="center", va="center")
    elbow(ax, [(11.62, 5.20), (11.10, 5.20), (11.10, 3.95), (10.54, 3.95)],
          color=SLATE, dashed=True)
    txt(ax, 10.62, 4.06, "baca", size=6.2, color=SLATE, bold=True, va="bottom")

    elbow(ax, [(11.70, r4 + 0.53), (11.45, r4 + 0.53), (11.45, 3.05),
               (11.62, 3.05)],
          color=INDIGO)
    txt(ax, 11.60, r4 + 0.36, "HTTP JSON (C13)", size=6.3, color=INDIGO_D,
        bold=True, ha="left", va="top")

    txt(ax, 0.58, 0.92, "Garis putus-putus = state / riwayat / konfigurasi.  "
        "Hanya C9 yang memegang kredensial tulis router.",
        size=7.0, color=SLATE)
    save(fig, "02_container.png")


# ---------------------------------------------------------------------------
# 03 — sequence loop cepat
# ---------------------------------------------------------------------------
def d03():
    W, H = 15.6, 10.5
    fig, ax = canvas(W, H, 0.45)
    title(ax, W, 10.26, "Alur Loop Cepat — Satu Siklus Probe",
          "Dua kemungkinan: tanpa tulis ke router, atau tulis yang tervalidasi")

    people = [
        ("Scheduler", "C1", TEAL), ("Probe", "C2", TEAL), ("Observasi", "C3", TEAL),
        ("CUSUM", "C4", TEAL), ("Ambang", "C5", AMBER), ("Peta aksi", "C6", AMBER),
        ("Kuantisasi", "C7", AMBER), ("Safety", "C8", RED), ("Aktuator", "C9", NAVY),
        ("Store", "C10", INDIGO),
    ]
    x0, dx, bw = 1.05, 1.50, 1.34
    xs = [x0 + i * dx for i in range(len(people))]
    top, bot = 9.24, 1.05

    for (name, cid, col), x in zip(people, xs):
        ax.add_patch(FancyBboxPatch((x - bw / 2, top - 0.86), bw, 0.80,
                                    boxstyle="round,pad=0,rounding_size=0.06",
                                    facecolor=WHITE, edgecolor=col, lw=1.2, zorder=3))
        txt(ax, x, top - 0.16, name, size=7.0, color=NAVY, ha="center",
            va="top", bold=True, z=5)
        txt(ax, x, top - 0.50, cid, size=6.3, color=SLATE, ha="center", va="top", z=5)
        ax.plot([x, x], [top - 0.90, bot], color=LINE, lw=1.0,
                ls=(0, (3, 4)), zorder=1)

    def msg(i, j, yy, label, dashed=False, color=SLATE, above=True):
        arrow(ax, (xs[i], yy), (xs[j], yy), color=color, lw=1.2, dashed=dashed)
        mid = (xs[i] + xs[j]) / 2
        if above:
            txt(ax, mid, yy + 0.07, label, size=6.5, color=color, ha="center",
                va="bottom", bold=True)
        else:
            txt(ax, mid, yy - 0.07, label, size=6.5, color=color, ha="center",
                va="top", bold=True)

    def selfmsg(i, yy, label, color=SLATE):
        x = xs[i]
        ax.plot([x, x + 0.26, x + 0.26, x + 0.03], [yy, yy, yy - 0.30, yy - 0.30],
                color=color, lw=1.1, zorder=4)
        ax.annotate("", xy=(x + 0.03, yy - 0.30), xytext=(x + 0.19, yy - 0.30),
                    arrowprops=dict(arrowstyle="-|>", color=color, lw=1.1,
                                    mutation_scale=8, shrinkA=0, shrinkB=0), zorder=5)
        txt(ax, x + 0.34, yy + 0.04, label, size=6.4, color=color, va="bottom")

    msg(0, 1, 7.75, "cycle_k, t_mono", color=TEAL)
    selfmsg(1, 7.61, "probe M target × 3 jalur (paralel)", TEAL)
    msg(1, 2, 7.03, "rtt_ms, loss per jalur", color=TEAL)
    selfmsg(2, 6.89, "pola y → LLR", TEAL)
    msg(2, 3, 6.31, "llr", color=TEAL)
    selfmsg(3, 6.17, "S↓ atau S↑ sesuai status", TEAL)
    msg(3, 4, 5.59, "ambil h↓ / h↑ versi aktif", color=AMBER)
    msg(3, 9, 5.21, "simpan probe_sample + cusum_state", color=INDIGO)

    # frame alt
    ax.add_patch(Rectangle((0.62, 2.35), 14.58, 2.70, facecolor="none",
                           edgecolor=MUTED, lw=1.0, ls=(0, (4, 3)), zorder=2))
    ax.add_patch(Rectangle((0.62, 4.28), 0.90, 0.77, facecolor=WHITE,
                           edgecolor=MUTED, lw=1.0, zorder=3))
    txt(ax, 1.07, 4.97, "alt", size=6.9, color=INK, ha="center", bold=True)
    txt(ax, 1.07, 4.74, "[kondisi]", size=6.0, color=SLATE, ha="center")

    txt(ax, 1.68, 4.92, "tidak ada transisi status", size=7.0, color=GREEN,
        bold=True)
    msg(3, 0, 4.48, "selesai — 0 tulis ke router", dashed=True, color=GREEN)
    ax.plot([0.62, 15.20], [4.30, 4.30], color=MUTED, lw=0.9,
            ls=(0, (4, 3)), zorder=2)
    txt(ax, 1.68, 4.18, "transisi status", size=7.0, color=AMBER_D, bold=True)

    msg(3, 5, 3.84, "status[] baru", color=AMBER)
    msg(5, 6, 3.50, "w_target[]", color=AMBER)
    msg(6, 7, 3.16, "bucket_map, remap_count", color=AMBER)
    msg(7, 8, 2.82, "izin tulis (S1–S7)", color=RED)
    msg(8, 9, 1.72, "decision_log + latency", color=INDIGO)
    msg(8, 0, 1.40, "selesai", dashed=True, color=NAVY)

    txt(ax, 15.10, 2.22, "di dalam alt: aktuator menulis batch lalu membaca balik "
        "untuk verifikasi", size=6.3, color=NAVY, ha="right", va="top", bold=True)

    txt(ax, 0.62, 0.52, "Simpan sampel dan catat keputusan selalu terjadi sebelum "
        "aksi dianggap sah — catat dulu, tulis kemudian.",
        size=7.0, color=SLATE)
    save(fig, "03_alur_cepat.png")


# ---------------------------------------------------------------------------
# 04 — state machine
# ---------------------------------------------------------------------------
def d04():
    W, H = 12.0, 8.4
    fig, ax = canvas(W, H, 0.60)
    title(ax, W, 8.16, "State Machine Status Jalur",
          "Dua ambang asimetris + periode tahan = anti-flapping")

    box(ax, 4.15, 6.05, 3.70, 1.12, "TIDAK_DIKETAHUI", "startup · alat ukur rusak",
        MUTED, "#F1F3F5", 9.2, 6.8, center=True)
    box(ax, 1.10, 3.22, 3.70, 1.10, "SEHAT", "bobot nominal", GREEN, GREEN_T,
        9.6, 6.8, center=True)
    box(ax, 7.20, 3.22, 3.70, 1.10, "DIEVAKUASI", "bobot 0 · porsi dialihkan",
        RED, RED_T, 9.6, 6.8, center=True)

    arrow(ax, (4.90, 6.05), (2.95, 4.32), color=GREEN, rad=0.12)
    txt(ax, 2.62, 5.24, "k siklus valid", size=6.8, color=GREEN, bold=True,
        ha="center", va="bottom")
    txt(ax, 2.62, 5.02, "& S↓ < h↓", size=6.8, color=GREEN, bold=True,
        ha="center", va="top")

    arrow(ax, (7.10, 6.05), (9.05, 4.32), color=RED, rad=-0.12)
    txt(ax, 9.24, 5.16, "S↓ ≥ h↓", size=6.8, color=RED, bold=True, ha="center",
        va="bottom")

    arrow(ax, (4.80, 3.55), (7.20, 3.55), color=RED, rad=-0.18)
    txt(ax, 6.00, 2.98, "S↓ ≥ h↓  (evakuasi)", size=6.9, color=RED, bold=True,
        ha="center", va="top")
    arrow(ax, (7.20, 3.99), (4.80, 3.99), color=GREEN, rad=-0.18)
    txt(ax, 6.00, 4.52, "S↑ ≥ h↑  (pemulihan — lebih ketat)", size=6.9,
        color=GREEN, bold=True, ha="center", va="bottom")

    elbow(ax, [(5.30, 6.05), (5.30, 5.66), (1.50, 5.66), (1.50, 4.32)],
          color=MUTED, dashed=True)
    txt(ax, 3.42, 5.72, "data invalid > K siklus", size=6.6, color=SLATE,
        ha="center", va="bottom")

    ax.add_patch(FancyBboxPatch((1.10, 1.30), 9.80, 1.22,
                                boxstyle="round,pad=0,rounding_size=0.10",
                                facecolor=AMBER_T, edgecolor=AMBER,
                                lw=1.0, linestyle=(0, (5, 3)), zorder=1))
    txt(ax, 1.38, 2.30, "ZONA PENYANGGA", size=7.0, color=AMBER_D, bold=True)
    txt(ax, 1.38, 2.00, "h↓ < h↑  →  setelah transisi, transisi balik ditahan "
        "selama hold_time (2 × Δt)", size=7.1, color=INK)
    txt(ax, 1.38, 1.68, "h↑ lebih tinggi = pemulihan lebih hati-hati; besarnya "
        "diturunkan dari biaya & headroom.", size=7.1, color=SLATE)

    txt(ax, 1.10, 0.84, "TIDAK_DIKETAHUI diperlakukan SEHAT untuk peta aksi "
        "(provisional), tetapi tidak memicu tulis sampai data valid.", size=7.0,
        color=SLATE)
    txt(ax, 1.10, 0.52, "DIEVAKUASI hanya memengaruhi koneksi baru — koneksi aktif "
        "tetap di jalur asalnya (komitmen per-koneksi).", size=7.0, color=SLATE)
    save(fig, "04_state_jalur.png")


# ---------------------------------------------------------------------------
# 05 — deployment
# ---------------------------------------------------------------------------
def d05():
    W, H = 14.4, 10.6
    fig, ax = canvas(W, H, 0.50)
    title(ax, W, 10.34, "Peta Deployment — Segmen, Alamat, dan Penempatan",
          "Kontroler di LAN manajemen; data plane tetap di router")

    # --- kuadran atas kiri: WAN
    band(ax, 0.30, 6.30, 6.05, 2.80, "JALUR WAN", TEAL, "#FBFDFD", "1 FO + 2 LEO")
    for i, (h, s, c, f) in enumerate([
            ("WAN1 FO", "IndiHome", TEAL, TEAL_T),
            ("WAN2 LEO", "Starlink A", AMBER, AMBER_T),
            ("WAN3 LEO", "Starlink B", AMBER, AMBER_T)]):
        box(ax, 0.55 + i * 1.91, 6.85, 1.78, 0.80, h, s, c, f, 8.0, 6.2)
    txt(ax, 0.55, 6.45, "100 / 80 / 80 Mbps · satu ether atau ONT per jalur",
        size=6.5, color=SLATE, va="bottom")

    # --- kuadran atas kanan: manajemen
    band(ax, 6.60, 6.30, 7.50, 2.80, "LAN MANAJEMEN · VLAN 99", INDIGO,
         "#FCFCFF", "10.99.0.0/24")
    box(ax, 6.88, 7.00, 2.62, 1.10, "Router produksi", "10.99.0.2 · REST 443",
        NAVY, "#EEF2F6", 8.2, 6.4)
    box(ax, 10.22, 6.95, 3.60, 1.20, "Server kontroler",
        ["10.99.0.10 · ctrl-fast / ctrl-api",
         "operator: browser → :8080"],
        INDIGO, INDIGO_T, 8.2, 6.3)

    arrow(ax, (9.50, 7.55), (10.22, 7.55), color=NAVY, double=True)
    txt(ax, 9.86, 7.63, "REST", size=6.0, color=NAVY, ha="center", va="bottom",
        bold=True)

    # --- kuadran bawah kiri: LAN pelanggan
    band(ax, 0.30, 0.30, 6.05, 5.45, "LAN PELANGGAN · 10.10.0.0/24", TEAL,
         "#FBFDFD", "ether4 · trunk", label_pos="bottom")
    box(ax, 0.60, 3.95, 2.40, 0.88, "Switch client", "uplink ether4",
        TEAL, TEAL_T, 8.2, 6.3)
    box(ax, 0.60, 2.75, 2.40, 0.88, "Pelanggan", "RT/RW Net",
        TEAL, TEAL_T, 8.2, 6.3)
    arrow(ax, (1.80, 3.95), (1.80, 3.63), color=TEAL)
    box(ax, 3.25, 2.50, 2.85, 2.33, "Catatan", [
        "• pengalamatan pelanggan",
        "  tidak berubah",
        "• perubahan rasio hanya",
        "  memengaruhi koneksi baru",
        "• rollback tidak memutus",
        "  koneksi aktif"], TEAL, WHITE, 7.5, 6.2)

    # jalur data: router -> switch, menyusuri kanal antar-band
    elbow(ax, [(6.88, 8.58), (6.45, 8.58), (6.45, 5.92), (1.80, 5.92),
               (1.80, 4.83)], color=TEAL)
    txt(ax, 2.20, 5.99, "trafik pelanggan", size=6.4, color=TEAL_D, bold=True,
        va="bottom")

    # --- kuadran bawah kanan: zona uji
    band(ax, 6.60, 0.30, 7.50, 5.45, "ZONA UJI · 10.98.0.0/24", AMBER, "#FFFDF9",
         "pembanding B / C / E")
    box(ax, 6.88, 3.52, 3.25, 1.02, "Gateway uji",
        "MikroTik ke-2 / mini-PC nftables", AMBER, AMBER_T, 8.1, 5.9, dash=True)
    box(ax, 6.88, 1.88, 3.25, 0.95, "Klien uji", "ping · iperf3 · speedtest",
        AMBER, AMBER_T, 8.1, 6.3, dash=True)
    arrow(ax, (8.50, 3.52), (8.50, 2.83), color=AMBER, dashed=True)

    box(ax, 10.55, 1.88, 3.30, 2.66, "Titik injeksi gangguan", [
        "• tc netem loss / delay",
        "• cabut daya / halang dish",
        "• flap periodik",
        "• putus kabel FO",
        "",
        "Aturan: tidak pernah pada",
        "jalur produksi pelanggan."], AMBER, WHITE, 7.5, 6.1)

    txt(ax, 6.90, 4.76, "port LAN cadangan (ether10) bisa di-mirror ke gateway uji",
        size=6.2, color=AMBER_D, bold=True, va="bottom")

    legend(ax, 6.92, 1.28, [
        ("solid", "trafik data produksi", TEAL),
        ("dash", "jalur uji / port cadangan", AMBER),
    ], gap=0.30)
    save(fig, "05_deployment.png")


# ---------------------------------------------------------------------------
# 06 — dua loop
# ---------------------------------------------------------------------------
def d06():
    W, H = 14.6, 8.9
    fig, ax = canvas(W, H, 0.50)
    title(ax, W, 8.68, "Dua Skala Waktu — Loop Cepat dan Loop Lambat",
          "Deteksi berjalan per detik; estimasi biaya berjalan per menit")

    band(ax, 0.30, 4.95, 14.00, 2.80, "LOOP CEPAT", TEAL, "#FBFDFD",
         "setiap siklus probe · Δt ≈ 2,3 s")
    fast = [
        ("1  Probe", ["M target / jalur", "rtt & loss"]),
        ("2  Observasi", ["pola y → LLR", "(dua nilai)"]),
        ("3  CUSUM", ["S↓ / S↑", "akumulasi bukti"]),
        ("4  Ambang", ["bandingkan", "transisi status"]),
        ("5  Peta aksi", ["status → bobot", "SRLG-aware"]),
        ("6  Kuantisasi", ["bobot → N bucket", "remap minimal"]),
    ]
    fw, fh, gap = 2.06, 1.32, 0.20
    fx = [0.55 + i * (fw + gap) for i in range(6)]
    for (t, s), x in zip(fast, fx):
        box(ax, x, 5.40, fw, fh, t, s, TEAL, WHITE, 8.0, 6.4)
    for i in range(5):
        arrow(ax, (fx[i] + fw, 6.06), (fx[i + 1], 6.06), color=TEAL)

    elbow(ax, [(fx[5] + fw / 2, 5.40), (fx[5] + fw / 2, 5.16),
               (fx[0] + fw / 2, 5.16), (fx[0] + fw / 2, 5.40)],
          color=TEAL, dashed=True)
    txt(ax, 7.0, 5.21, "siklus berikutnya", size=6.6, color=TEAL_D,
        ha="center", va="bottom")

    txt(ax, 0.55, 4.62, "Tulis ke router hanya bila pemetaan bucket benar-benar "
        "berubah — 0 tulis pada siklus tanpa transisi.", size=7.0,
        color=TEAL_D, bold=True, va="center")

    band(ax, 0.30, 1.00, 14.00, 2.70, "LOOP LAMBAT", AMBER, "#FFFDF9",
         "setiap 60 s · tidak menyentuh status jalur")
    slow = [
        ("1  Cuplik tabel koneksi", ["koneksi baru, umur,", "byte per jalur"]),
        ("2  Estimasi parameter", ["λ · L · G · H", "median bergulir"]),
        ("3  Hitung β(H) & ambang", ["h↓ / h↑ baru", "+ nomor versi"]),
        ("4  Simpan & publikasikan", ["threshold_history", "untuk loop cepat"]),
    ]
    sw, sh, sgap = 2.90, 1.12, 0.42
    sx = [0.55 + i * (sw + sgap) for i in range(4)]
    for (t, s), x in zip(slow, sx):
        box(ax, x, 1.64, sw, sh, t, s, AMBER, WHITE, 7.9, 6.3)
    for i in range(3):
        arrow(ax, (sx[i] + sw, 2.20), (sx[i + 1], 2.20), color=AMBER)

    elbow(ax, [(sx[2] + sw / 2, 2.76), (sx[2] + sw / 2, 5.40)],
          color=INDIGO, dashed=True)
    txt(ax, sx[2] + sw / 2 + 0.18, 3.94, "pasangan ambang baru\n"
        "dipakai loop cepat\nberikutnya", size=6.7, color=INDIGO_D, bold=True)

    txt(ax, 0.55, 0.66, "Loop cepat hanya menjumlahkan & membandingkan (ringan). "
        "Loop lambat boleh mahal karena jarang berjalan.", size=7.1, color=SLATE,
        va="top")
    txt(ax, 0.55, 0.40, "Jika estimasi gagal: ambang terakhir dipertahankan dan "
        "ditandai stale — tidak pernah memakai nilai tebakan.", size=7.1,
        color=SLATE, va="top")
    save(fig, "06_dua_loop.png")


# ---------------------------------------------------------------------------
# SVG -> PNG (rujukan dari folder pembelajaran)
# ---------------------------------------------------------------------------
SVG_CLASS_MAP = {
    "box": {"fill": "#ffffff", "stroke": "#1e293b", "stroke-width": "1.5"},
    "box2": {"fill": "#ffffff", "stroke": "#1e293b", "stroke-width": "1.5"},
    "proc": {"fill": "#e0f2fe", "stroke": "#0284c7"},
    "c": {"fill": "#e0f2fe", "stroke": "#0284c7"},
    "dec": {"fill": "#fef3c7", "stroke": "#d97706"},
    "act": {"fill": "#dcfce7", "stroke": "#16a34a"},
    "l": {"fill": "#ede9fe", "stroke": "#7c3aed"},
    "txt": {"fill": "#0f172a", "font-size": "14px"},
    "txt2": {"fill": "#0f172a", "font-size": "14px"},
    "sm": {"fill": "#334155", "font-size": "12px"},
    "sm2": {"fill": "#334155", "font-size": "12px"},
}

ELEM_RE = re.compile(r"<(rect|text|polygon|circle|path|line)\b([^>]*?)/?>", re.S)
CLASS_RE = re.compile(r'\sclass="([^"]*)"')


def inline_svg_classes(svg):
    """Ganti class="..." dengan atribut presentasi agar renderer tanpa CSS
    tetap menggambar kotak berwarna (bukan hitam)."""
    # perbaiki karakter yang rusak di sumber (panah → )
    svg = svg.replace("\ufffd", "-")

    def repl(m):
        whole, tag, attrs = m.group(0), m.group(1), m.group(2)
        cm = CLASS_RE.search(attrs)
        if not cm:
            return whole
        classes = cm.group(1).split()
        attrs = CLASS_RE.sub("", attrs, count=1)
        present = {}
        for cls in classes:
            present.update(SVG_CLASS_MAP.get(cls, {}))
        # atribut eksplisit menang atas class
        for key in ("fill", "stroke", "font-size"):
            em = re.search(r'\s%s="([^"]*)"' % key, attrs)
            if em:
                present.pop(key, None)
        extra = "".join(' %s="%s"' % (k, v) for k, v in present.items())
        closing = "/>" if whole.rstrip().endswith("/>") else ">"
        return "<%s%s%s%s" % (tag, attrs, extra, closing)

    return ELEM_RE.sub(repl, svg)


def convert_svg():
    try:
        import pymupdf
    except ImportError:
        try:
            import fitz as pymupdf
        except ImportError:
            print("pymupdf tidak tersedia, lewati konversi SVG")
            return
    for src, dst in [("arsitektur_sistem.svg", "arsitektur_sistem.png"),
                     ("alur_algoritma.svg", "alur_algoritma.png")]:
        path = os.path.join(BASE, src)
        if not os.path.exists(path):
            print("tidak ada", path)
            continue
        with open(path, "r", encoding="utf-8", errors="replace") as fh:
            svg = inline_svg_classes(fh.read())
        doc = pymupdf.open(stream=svg.encode("utf-8"), filetype="svg")
        page = doc[0]
        pix = page.get_pixmap(dpi=200, alpha=False)
        out = os.path.join(BASE, dst)
        pix.save(out)
        doc.close()
        print("wrote", out)


if __name__ == "__main__":
    d01()
    d02()
    d03()
    d04()
    d05()
    d06()
    convert_svg()
