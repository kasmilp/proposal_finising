"""
Generate a crisp, minimalist, publication-grade 300 DPI visual storytelling diagram
for Slide 2 (Latar Belakang) of Presentasi_Sempro_Magister_UNHAS_2026.pptx.
Follows the 4-tier flow of the user's reference concept with clean vector icons,
latency/loss waveforms, NAT session flow visuals, and zero clutter.
"""
import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Circle, Rectangle, Polygon, FancyArrowPatch

OUT_PATH = r"c:\Users\kasmi\OneDrive\Dokumen\GitHub\proposal_finising\presentasi_ppt\assets_magister_unhas\visual_slide2_latar_belakang.png"

NAVY = "#0F2D52"
NAVY_SOFT = "#E8EFF7"
BLUE = "#1E4E8C"
TEAL = "#0F766E"
TEAL_BG = "#F0FDFA"
TEAL_MID = "#CCFBF1"
RED = "#B91C1C"
RED_BG = "#FEF2F2"
RED_MID = "#FECACA"
INK = "#1E293B"
GRAY = "#475569"
MUTED = "#64748B"
BORDER = "#CBD5E1"
BG_SOFT = "#F8FAFC"
WHITE = "#FFFFFF"

plt.rcParams["font.family"] = "sans-serif"
plt.rcParams["font.sans-serif"] = ["Arial", "DejaVu Sans"]


def rbox(ax, x, y, w, h, fc=WHITE, ec=BORDER, lw=1.1, r=0.14, ls="-", zorder=2):
    p = FancyBboxPatch((x, y), w, h, boxstyle=f"round,pad=0,rounding_size={r}",
                       fc=fc, ec=ec, lw=lw, ls=ls, zorder=zorder)
    ax.add_patch(p)
    return p


def arr(ax, x1, y1, x2, y2, col=GRAY, lw=1.5, ms=12, ls="-", rad=0.0, zorder=5):
    a = FancyArrowPatch((x1, y1), (x2, y2), arrowstyle="-|>", mutation_scale=ms,
                        color=col, lw=lw, ls=ls, connectionstyle=f"arc3,rad={rad}", zorder=zorder)
    ax.add_patch(a)
    return a


def draw_fiber_icon(ax, cx, cy, s=1.0, col=NAVY):
    """Minimalist geometric fiber-optic network nodes icon."""
    ax.plot([cx, cx - 0.24*s], [cy + 0.16*s, cy - 0.14*s], color=col, lw=1.8, zorder=4)
    ax.plot([cx, cx + 0.24*s], [cy + 0.16*s, cy - 0.14*s], color=col, lw=1.8, zorder=4)
    ax.plot([cx - 0.24*s, cx + 0.24*s], [cy - 0.14*s, cy - 0.14*s], color=col, lw=1.4, ls="--", zorder=4)
    for px, py in [(cx, cy + 0.18*s), (cx - 0.24*s, cy - 0.14*s), (cx + 0.24*s, cy - 0.14*s)]:
        ax.add_patch(Circle((px, py), 0.085*s, fc=WHITE, ec=col, lw=1.8, zorder=5))


def draw_satellite_icon(ax, cx, cy, s=1.0, col=NAVY):
    """Minimalist geometric LEO satellite + signal arcs icon."""
    # Rotated satellite body & solar panels
    ang = np.deg2rad(-35)
    c, sn = np.cos(ang), np.sin(ang)

    def rot_rect(dx, dy, rw, rh, fc=WHITE):
        pts = np.array([[-rw/2, -rh/2], [rw/2, -rh/2], [rw/2, rh/2], [-rw/2, rh/2]])
        pts[:, 0] += dx
        pts[:, 1] += dy
        rpts = np.column_stack([cx + pts[:, 0]*c - pts[:, 1]*sn, cy + pts[:, 0]*sn + pts[:, 1]*c])
        ax.add_patch(Polygon(rpts, closed=True, fc=fc, ec=col, lw=1.5, zorder=5))

    rot_rect(0, 0.05*s, 0.18*s, 0.16*s, fc=NAVY_SOFT)
    rot_rect(-0.24*s, 0.05*s, 0.20*s, 0.11*s, fc=WHITE)
    rot_rect(0.24*s, 0.05*s, 0.20*s, 0.11*s, fc=WHITE)
    # Signal waves downward-left
    theta = np.linspace(np.deg2rad(205), np.deg2rad(265), 25)
    for rad_w in (0.17*s, 0.27*s):
        ax.plot(cx - 0.02*s + rad_w*np.cos(theta), cy - 0.02*s + rad_w*np.sin(theta),
                color=RED, lw=1.4, zorder=4)


def draw_mini_wave(ax, x0, y0, w, h, kind="fo"):
    """Draw tiny crisp RTT/packet-loss waveform chart inside Tier 1 cards."""
    rbox(ax, x0, y0, w, h, fc=BG_SOFT, ec="#E2E8F0", lw=0.8, r=0.06, zorder=3)
    xs = np.linspace(x0 + 0.08, x0 + w - 0.08, 42)
    if kind == "fo":
        ys = np.full_like(xs, y0 + h * 0.28) + 0.02 * np.sin(np.linspace(0, 12, 42))
        # One congestion hump
        bump = np.exp(-((xs - (x0 + w * 0.65)) / (w * 0.11)) ** 2) * (h * 0.48)
        ys = ys + bump
        ax.plot(xs, ys, color=TEAL, lw=1.6, zorder=4)
        ax.text(x0 + w * 0.65, y0 + h * 0.85, "kongesti", ha="center", va="center",
                fontsize=6.8, color=GRAY, style="italic", zorder=5)
    else:
        rng = np.random.default_rng(7)
        base = y0 + h * 0.30 + rng.normal(0, h * 0.05, size=42)
        # Periodic 15s spikes + rain fade rise
        for sp in (8, 17, 26, 35):
            base[sp] += h * 0.42
        base[20:32] += h * 0.18
        ys = np.clip(base, y0 + h * 0.12, y0 + h * 0.86)
        ax.plot(xs, ys, color=RED, lw=1.5, zorder=4)
        # Loss markers
        ax.scatter([xs[17], xs[26]], [ys[17], ys[26]], s=18, color=RED, marker="x", lw=1.4, zorder=5)
        ax.text(x0 + w * 0.50, y0 + h * 0.88, "fluktuasi RTT & loss", ha="center", va="center",
                fontsize=6.8, color=RED, style="italic", zorder=5)


def draw_badge(ax, cx, cy, kind="ok"):
    """Crisp minimalist vector check or cross circle badge (no missing font glyphs!)."""
    if kind == "ok":
        ax.add_patch(Circle((cx, cy), 0.085, fc=TEAL_MID, ec=TEAL, lw=1.1, zorder=5))
        ax.plot([cx - 0.042, cx - 0.010, cx + 0.048], [cy - 0.004, cy - 0.036, cy + 0.038],
                color=TEAL, lw=1.6, solid_capstyle="round", zorder=6)
    else:
        ax.add_patch(Circle((cx, cy), 0.085, fc=RED_MID, ec=RED, lw=1.1, zorder=5))
        ax.plot([cx - 0.036, cx + 0.036], [cy - 0.036, cy + 0.036], color=RED, lw=1.6, solid_capstyle="round", zorder=6)
        ax.plot([cx - 0.036, cx + 0.036], [cy + 0.036, cy - 0.036], color=RED, lw=1.6, solid_capstyle="round", zorder=6)


def make_slide2_visual():
    fig, ax = plt.subplots(figsize=(12.23, 5.78), dpi=300)
    ax.set_xlim(0, 12.23)
    ax.set_ylim(0, 5.78)
    ax.axis("off")
    fig.patch.set_facecolor(WHITE)

    # Subtle outer visual canvas border (minimalist, like user's reference frame)
    rbox(ax, 0.04, 0.04, 12.15, 5.70, fc=BG_SOFT, ec=BORDER, lw=1.0, r=0.16, zorder=1)

    # =========================================================================
    # TIER 1 (y = 4.24 .. 5.56): JARINGAN MULTI-WAN HETEROGEN
    # =========================================================================
    rbox(ax, 0.24, 4.24, 11.75, 1.32, fc=WHITE, ec=NAVY, lw=1.2, r=0.14, zorder=2)
    ax.text(0.46, 5.34, "1. DINAMIKA KUALITAS JARINGAN MULTI-WAN HETEROGEN",
            ha="left", va="center", fontsize=9.2, fontweight="bold", color=NAVY, zorder=4)

    # Vertical divider between Fiber Optic & Satelit LEO
    ax.plot([6.115, 6.115], [4.36, 5.18], color=BORDER, lw=1.0, zorder=3)

    # Left sub-panel: Fiber Optic
    draw_fiber_icon(ax, 0.78, 4.76, s=0.95, col=TEAL)
    ax.text(1.22, 4.92, "Fiber Optic", ha="left", va="center", fontsize=11.0, fontweight="bold", color=NAVY, zorder=4)
    ax.text(1.22, 4.58, "Latensi stabil, namun dapat\nterdegradasi saat kongesti", ha="left", va="center",
            fontsize=8.3, color=GRAY, linespacing=1.22, zorder=4)
    draw_mini_wave(ax, 3.62, 4.38, 2.25, 0.76, kind="fo")

    # Right sub-panel: Satelit LEO
    draw_satellite_icon(ax, 6.66, 4.76, s=1.05, col=NAVY)
    ax.text(7.14, 4.92, "Satelit LEO (Starlink)", ha="left", va="center", fontsize=11.0, fontweight="bold", color=NAVY, zorder=4)
    ax.text(7.14, 4.58, "Fluktuasi RTT & packet loss\n(cuaca / siklus handover 15 dtk)", ha="left", va="center",
            fontsize=8.3, color=GRAY, linespacing=1.22, zorder=4)
    draw_mini_wave(ax, 9.52, 4.38, 2.25, 0.76, kind="leo")

    # Connector arrow Tier 1 -> Tier 2 (splits to Left & Right boxes)
    ax.plot([6.115, 6.115], [4.24, 4.08], color=GRAY, lw=1.5, zorder=4)
    ax.plot([3.12, 9.11], [4.08, 4.08], color=GRAY, lw=1.5, zorder=4)
    arr(ax, 3.12, 4.08, 3.12, 3.87, col=GRAY, lw=1.5, ms=11)
    arr(ax, 9.11, 4.08, 9.11, 3.87, col=GRAY, lw=1.5, ms=11)

    # =========================================================================
    # TIER 2 (y = 2.26 .. 3.85): LOAD BALANCING STATIS vs DINAMIS (MIGRASI AKTIF)
    # =========================================================================
    # --- LEFT CARD: Load Balancing Statis ---
    rbox(ax, 0.24, 2.26, 5.75, 1.59, fc=WHITE, ec=BORDER, lw=1.2, r=0.14, zorder=2)
    ax.text(0.46, 3.63, "2. Load Balancing Statis", ha="left", va="center",
            fontsize=10.5, fontweight="bold", color=NAVY, zorder=4)
    ax.plot([0.46, 5.78], [3.46, 3.46], color="#E2E8F0", lw=0.9, zorder=3)

    # Mini flow diagram inside Left Card (Client -> Router -> FO OK, LEO BAD still gets 1/3!)
    rbox(ax, 0.48, 2.86, 0.82, 0.44, fc=NAVY_SOFT, ec=NAVY, lw=1.0, r=0.07, zorder=4)
    ax.text(0.89, 3.08, "Klien", ha="center", va="center", fontsize=7.6, fontweight="bold", color=NAVY, zorder=5)
    rbox(ax, 1.62, 2.86, 0.96, 0.44, fc=NAVY, ec=NAVY, lw=1.0, r=0.07, zorder=4)
    ax.text(2.10, 3.08, "Rasio Tetap\n1 : 1 : 1", ha="center", va="center", fontsize=6.9, fontweight="bold", color=WHITE, zorder=5)
    arr(ax, 1.32, 3.08, 1.60, 3.08, col=NAVY, lw=1.3, ms=9)

    rbox(ax, 3.22, 3.16, 0.88, 0.24, fc=TEAL_BG, ec=TEAL, lw=0.9, r=0.05, zorder=4)
    ax.text(3.66, 3.28, "FO (Sehat)", ha="center", va="center", fontsize=6.8, fontweight="bold", color=TEAL, zorder=5)
    rbox(ax, 3.22, 2.82, 0.88, 0.24, fc=RED_BG, ec=RED, lw=1.0, r=0.05, zorder=4)
    ax.text(3.66, 2.94, "LEO (Buruk)", ha="center", va="center", fontsize=6.8, fontweight="bold", color=RED, zorder=5)
    arr(ax, 2.60, 3.16, 3.20, 3.27, col=TEAL, lw=1.3, ms=9)
    arr(ax, 2.60, 3.00, 3.20, 2.94, col=RED, lw=1.6, ms=9)
    ax.text(2.88, 2.75, "tetap masuk!", ha="center", va="center", fontsize=6.4, fontweight="bold", color=RED, zorder=5)

    # Compact status list right side of mini diagram with crisp vector badges
    draw_badge(ax, 4.30, 3.24, "ok")
    ax.text(4.46, 3.22, "Menjaga\nkonsistensi sesi", ha="left", va="center", fontsize=7.6, fontweight="bold", color=TEAL, zorder=5)
    draw_badge(ax, 4.30, 2.88, "no")
    ax.text(4.46, 2.86, "Tidak adaptif\nsaat degradasi", ha="left", va="center", fontsize=7.6, fontweight="bold", color=RED, zorder=5)
    ax.text(3.12, 2.44, "Koneksi baru terus diarahkan ke jalur terdegradasi & terikat hingga selesai",
            ha="center", va="center", fontsize=7.5, color=GRAY, zorder=5)

    # --- RIGHT CARD: Load Balancing Dinamis (Migrasi Aktif) ---
    rbox(ax, 6.24, 2.26, 5.75, 1.59, fc=WHITE, ec=RED, lw=1.1, r=0.14, zorder=2)
    ax.text(6.46, 3.63, "3. Load Balancing Dinamis (Migrasi Koneksi Aktif)", ha="left", va="center",
            fontsize=10.5, fontweight="bold", color=NAVY, zorder=4)
    ax.plot([6.46, 11.78], [3.46, 3.46], color="#E2E8F0", lw=0.9, zorder=3)

    # Mini NAT break diagram inside Right Card
    rbox(ax, 6.48, 2.86, 0.90, 0.44, fc=NAVY_SOFT, ec=NAVY, lw=1.0, r=0.07, zorder=4)
    ax.text(6.93, 3.08, "Sesi Aktif\n(TCP/NAT)", ha="center", va="center", fontsize=6.9, fontweight="bold", color=NAVY, zorder=5)
    rbox(ax, 7.82, 3.14, 1.00, 0.26, fc=RED_BG, ec=RED, lw=1.0, r=0.05, zorder=4)
    ax.text(8.32, 3.27, "IP Publik ISP-A", ha="center", va="center", fontsize=6.6, fontweight="bold", color=RED, zorder=5)
    rbox(ax, 7.82, 2.78, 1.00, 0.26, fc=NAVY_SOFT, ec=BLUE, lw=1.0, r=0.05, zorder=4)
    ax.text(8.32, 2.91, "IP Publik ISP-B", ha="center", va="center", fontsize=6.6, fontweight="bold", color=BLUE, zorder=5)
    arr(ax, 7.40, 3.15, 7.80, 3.26, col=GRAY, lw=1.2, ms=9)
    arr(ax, 8.85, 3.24, 8.85, 2.91, col=RED, lw=1.5, ms=9, ls="--", rad=-0.45)
    ax.text(9.38, 3.07, "NAT berubah\n→ Sesi Putus!", ha="center", va="center", fontsize=6.8, fontweight="bold", color=RED,
            bbox=dict(boxstyle="round,pad=0.18", fc=RED_BG, ec=RED, lw=0.8), zorder=6)

    draw_badge(ax, 10.12, 3.24, "ok")
    ax.text(10.28, 3.22, "Adaptif kualitas\njalur", ha="left", va="center", fontsize=7.6, fontweight="bold", color=TEAL, zorder=5)
    draw_badge(ax, 10.12, 2.88, "no")
    ax.text(10.28, 2.86, "Ganggu sesi\naktif (NAT)", ha="left", va="center", fontsize=7.6, fontweight="bold", color=RED, zorder=5)
    ax.text(9.11, 2.44, "Memindahkan sesi aktif antar-ISP mengubah alamat IP publik & memutus koneksi",
            ha="center", va="center", fontsize=7.5, color=GRAY, zorder=5)

    # Connector arrows Tier 2 -> Tier 3 (converging into Research Gap)
    ax.plot([3.12, 3.12], [2.26, 2.10], color=GRAY, lw=1.5, zorder=4)
    ax.plot([9.11, 9.11], [2.26, 2.10], color=GRAY, lw=1.5, zorder=4)
    ax.plot([3.12, 9.11], [2.10, 2.10], color=GRAY, lw=1.5, zorder=4)
    arr(ax, 6.115, 2.10, 6.115, 1.91, col=NAVY, lw=1.7, ms=12)

    # =========================================================================
    # TIER 3 (y = 1.24 .. 1.89): CELAH PENELITIAN (RESEARCH GAP)
    # =========================================================================
    rbox(ax, 0.24, 1.24, 11.75, 0.65, fc=NAVY_SOFT, ec=NAVY, lw=1.3, r=0.12, zorder=2)
    rbox(ax, 0.36, 1.38, 2.05, 0.37, fc=NAVY, ec=NAVY, lw=0.8, r=0.09, zorder=4)
    ax.text(1.385, 1.565, "4. CELAH PENELITIAN", ha="center", va="center",
            fontsize=8.6, fontweight="bold", color=WHITE, zorder=5)
    ax.text(2.60, 1.565,
            "Bagaimana menyesuaikan rasio pembagian beban secara adaptif (kualitas jalur & kondisi operasional)\ntanpa memindahkan sesi koneksi yang sedang berjalan?",
            ha="left", va="center", fontsize=9.4, fontweight="bold", color=NAVY, linespacing=1.22, zorder=5)

    # Connector arrow Tier 3 -> Tier 4
    arr(ax, 6.115, 1.24, 6.115, 1.00, col=TEAL, lw=2.0, ms=13)

    # =========================================================================
    # TIER 4 (y = 0.16 .. 0.98): SOLUSI YANG DIUSULKAN (TEAL HIGHLIGHT)
    # =========================================================================
    rbox(ax, 0.24, 0.16, 11.75, 0.82, fc=TEAL_BG, ec=TEAL, lw=1.8, r=0.14, zorder=2)

    # Left visual schematic inside Tier 4: Hitless split (Old stays, New adapts)
    rbox(ax, 0.42, 0.28, 3.88, 0.58, fc=WHITE, ec=TEAL, lw=1.0, r=0.09, zorder=3)
    ax.text(0.56, 0.68, "Sesi Lama  →  Tetap di gateway awal (NAT aman)", ha="left", va="center",
            fontsize=7.3, fontweight="bold", color=NAVY, zorder=5)
    ax.text(0.56, 0.42, "Sesi Baru  →  Rasio disesuaikan adaptif ke jalur sehat", ha="left", va="center",
            fontsize=7.3, fontweight="bold", color=TEAL, zorder=5)

    arr(ax, 4.34, 0.57, 4.66, 0.57, col=TEAL, lw=1.6, ms=10)

    # Right core solution headline & 3 pillars
    ax.text(4.82, 0.78, "5. SOLUSI YANG DIUSULKAN", ha="left", va="center",
            fontsize=8.0, fontweight="bold", color=TEAL, zorder=5)
    ax.text(4.82, 0.52, "Histeresis Asimetris Sekuensial dengan Ambang Adaptif",
            ha="left", va="center", fontsize=12.4, fontweight="bold", color=NAVY, zorder=5)
    ax.text(4.82, 0.28, "Keandalan koneksi   •   Stabilitas keputusan   •   Pemanfaatan kapasitas",
            ha="left", va="center", fontsize=8.8, fontweight="bold", color=TEAL, zorder=5)

    plt.subplots_adjust(left=0.002, right=0.998, top=0.998, bottom=0.002)
    plt.savefig(OUT_PATH, dpi=300, facecolor=WHITE)
    plt.close(fig)
    print("Generated visual Slide 2:", OUT_PATH)


if __name__ == "__main__":
    make_slide2_visual()
