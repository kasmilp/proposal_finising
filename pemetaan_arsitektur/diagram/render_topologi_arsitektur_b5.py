# -*- coding: utf-8 -*-
"""Render B5-portrait 1:1 print-ready (137 x 127 mm @ 600 DPI + SVG) black-and-white
academic network topology & system architecture diagram (Gambar 8: Gambaran Umum
Arsitektur Sistem) matching the B5 monograph print series of proposal_baru.docx.

Outputs:
- pemetaan_arsitektur/diagram/topologi_arsitektur_sistem_B5.png (3236x3000 px @ 600 DPI)
- pemetaan_arsitektur/diagram/topologi_arsitektur_sistem_B5.svg (vector)
"""
import pathlib
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

OUT_DIR = pathlib.Path(__file__).resolve().parent
OUT_PNG = OUT_DIR / "topologi_arsitektur_sistem_B5.png"
OUT_SVG = OUT_DIR / "topologi_arsitektur_sistem_B5.svg"

FG = "#000000"
BG = "#FFFFFF"

plt.rcParams["font.family"] = "sans-serif"
plt.rcParams["font.sans-serif"] = ["Arial", "DejaVu Sans", "Liberation Sans"]
plt.rcParams["mathtext.fontset"] = "dejavusans"
plt.rcParams["svg.fonttype"] = "none"

# Exact B5 printable width: 137 mm = 5.3937 in; height: 127 mm = 5.0000 in
FIG_W = 5.3937
FIG_H = 5.0000

DASH_LONG = (0, (6.0, 3.8))
DASH_DOT = (0, (1.8, 3.2))


def draw_rbox(
    ax, x, y, w, h, *,
    r=0.06, lw=1.0, ls="-", facecolor=BG, zorder=3
):
    """Draw a crisp rounded rectangle with bottom-left (x, y) and size (w, h)."""
    patch = FancyBboxPatch(
        (x, y), w, h,
        boxstyle=f"round,pad=0,rounding_size={r}",
        facecolor=facecolor,
        edgecolor=FG,
        linewidth=lw,
        linestyle=ls,
        zorder=zorder,
    )
    ax.add_patch(patch)
    return {
        "x": x, "y": y, "w": w, "h": h,
        "cx": x + w / 2.0, "cy": y + h / 2.0,
        "left": x, "right": x + w, "bottom": y, "top": y + h,
    }


def draw_line(ax, xs, ys, *, lw=1.05, ls="-", zorder=2):
    ax.plot(
        xs, ys,
        color=FG,
        linewidth=lw,
        linestyle=ls,
        solid_joinstyle="miter",
        solid_capstyle="butt",
        dash_joinstyle="miter",
        dash_capstyle="butt",
        zorder=zorder,
    )


def main():
    fig, ax = plt.subplots(figsize=(FIG_W, FIG_H), dpi=600)
    fig.patch.set_facecolor(BG)
    ax.set_facecolor(BG)
    ax.set_xlim(0.0, FIG_W)
    ax.set_ylim(0.0, FIG_H)
    ax.set_aspect("equal")
    ax.axis("off")

    # ------------------------------------------------------------------
    # Horizontal grid constants (137 mm = 5.3937 in, balanced 0.09 in margins)
    # ------------------------------------------------------------------
    ML = 0.09
    MR = FIG_W - 0.09   # 5.3037
    USABLE_W = MR - ML  # 5.2137

    # Row 1: Three equal WAN boxes across full usable width
    wan_gap = 0.15
    wan_w = (USABLE_W - 2 * wan_gap) / 3.0  # 1.6379
    wan_h = 0.58
    wan_y = 4.30

    x_wan1 = ML
    x_wan2 = ML + wan_w + wan_gap
    x_wan3 = ML + 2 * (wan_w + wan_gap)

    wan1 = draw_rbox(ax, x_wan1, wan_y, wan_w, wan_h, r=0.065, lw=1.0)
    ax.text(
        wan1["cx"], wan_y + 0.425, "WAN1 \u00b7 Fiber Optik (FO)",
        ha="center", va="center", fontsize=7.5, fontweight="bold", color=FG, zorder=5
    )
    ax.text(
        wan1["cx"], wan_y + 0.175,
        "IndiHome \u00b7 ONT 4 port LAN\n(router: ether3-ISP-C)",
        ha="center", va="center", fontsize=6.35, color=FG, linespacing=1.28, zorder=5
    )

    wan2 = draw_rbox(ax, x_wan2, wan_y, wan_w, wan_h, r=0.065, lw=1.0)
    ax.text(
        wan2["cx"], wan_y + 0.425, "WAN2 \u00b7 Starlink A",
        ha="center", va="center", fontsize=7.5, fontweight="bold", color=FG, zorder=5
    )
    ax.text(
        wan2["cx"], wan_y + 0.175,
        "LEO \u00b7 Gen 4 \u00b7 2 port LAN\n(router: ether1-ISP-A)",
        ha="center", va="center", fontsize=6.35, color=FG, linespacing=1.28, zorder=5
    )

    wan3 = draw_rbox(ax, x_wan3, wan_y, wan_w, wan_h, r=0.065, lw=1.0)
    ax.text(
        wan3["cx"], wan_y + 0.425, "WAN3 \u00b7 Starlink B",
        ha="center", va="center", fontsize=7.5, fontweight="bold", color=FG, zorder=5
    )
    ax.text(
        wan3["cx"], wan_y + 0.175,
        "LEO \u00b7 Gen 4 \u00b7 2 port LAN\n(router: ether2-ISP-B)",
        ha="center", va="center", fontsize=6.35, color=FG, linespacing=1.28, zorder=5
    )

    # ------------------------------------------------------------------
    # Row 2: Router MikroTik (thick solid) & Lingkungan Uji Terkendali (dashed)
    # ------------------------------------------------------------------
    rtr_x = ML
    rtr_w = 3.58
    rtr_h = 1.06
    rtr_y = 2.66

    gutter_x = rtr_x + rtr_w + 0.09   # x = 3.76 (clean vertical channel)
    test_x = rtr_x + rtr_w + 0.18     # x = 3.85
    test_w = MR - test_x              # 1.4537

    rtr = draw_rbox(ax, rtr_x, rtr_y, rtr_w, rtr_h, r=0.07, lw=1.65)
    ax.text(
        rtr["cx"], rtr_y + 0.87,
        "Router MikroTik RB1100AHx4 (RouterOS 7.22.2)",
        ha="center", va="center", fontsize=8.0, fontweight="bold", color=FG, zorder=5
    )
    ax.text(
        rtr["cx"], rtr_y + 0.625,
        "WAN1 (FO / ether3-ISP-C) \u00b7 WAN2 (SL-A / ether1-ISP-A) \u00b7 WAN3 (SL-B / ether2-ISP-B)",
        ha="center", va="center", fontsize=5.95, color=FG, zorder=5
    )
    ax.text(
        rtr["cx"], rtr_y + 0.405,
        "Data plane PCC: N bucket hash \u2192 routing-mark",
        ha="center", va="center", fontsize=6.55, color=FG, zorder=5
    )
    ax.text(
        rtr["cx"], rtr_y + 0.185,
        "NAT / conntrack (komitmen per-koneksi) & eksekutor /ping per antarmuka WAN",
        ha="center", va="center", fontsize=6.3, color=FG, zorder=5
    )

    test_env = draw_rbox(ax, test_x, rtr_y, test_w, rtr_h, r=0.07, lw=1.05, ls=DASH_LONG)
    ax.text(
        test_env["cx"], rtr_y + 0.88,
        "Lingkungan Uji Terkendali",
        ha="center", va="center", fontsize=7.05, fontweight="bold", color=FG, zorder=5
    )
    ax.text(
        test_env["cx"], rtr_y + 0.43,
        "(pada host Server Controller)\n"
        "\u2022 Aktuator pembanding:\n"
        "Linux nftables (mode bayangan)\n"
        "\u2022 Injeksi gangguan:\n"
        "tc/netem pada jalur probe",
        ha="center", va="center", fontsize=6.1, color=FG, linespacing=1.34, zorder=5
    )

    # ------------------------------------------------------------------
    # Row 3 & Row 4: Switch Client + Pelanggan | Server Controller | Switch Uji + Klien Uji
    # ------------------------------------------------------------------
    sw_c_x = ML
    sw_c_w = 0.96
    sw_c_h = 0.52
    sw_c_y = 1.66

    pel_h = 0.46
    pel_y = 0.94

    srv_x = sw_c_x + sw_c_w + 0.10  # 1.15
    srv_w = (rtr_x + rtr_w) - srv_x # 2.52 (right edge aligns with Router!)
    srv_y = pel_y                   # bottom aligns with Pelanggan & Klien Uji
    srv_h = (sw_c_y + sw_c_h) - srv_y  # 1.24

    sw_c = draw_rbox(ax, sw_c_x, sw_c_y, sw_c_w, sw_c_h, r=0.06, lw=1.0)
    ax.text(
        sw_c["cx"], sw_c_y + 0.34, "Switch Client",
        ha="center", va="center", fontsize=7.25, fontweight="bold", color=FG, zorder=5
    )
    ax.text(
        sw_c["cx"], sw_c_y + 0.15, "24 port LAN",
        ha="center", va="center", fontsize=6.3, color=FG, zorder=5
    )

    pel = draw_rbox(ax, sw_c_x, pel_y, sw_c_w, pel_h, r=0.22, lw=1.0)
    ax.text(
        pel["cx"], pel_y + 0.295, "Pelanggan",
        ha="center", va="center", fontsize=7.25, fontweight="bold", color=FG, zorder=5
    )
    ax.text(
        pel["cx"], pel_y + 0.125, "RT/RW Net",
        ha="center", va="center", fontsize=6.3, color=FG, zorder=5
    )

    srv = draw_rbox(ax, srv_x, srv_y, srv_w, srv_h, r=0.07, lw=1.65)
    ax.text(
        srv["cx"], srv_y + srv_h - 0.17,
        "Server Controller (Port MGMT)",
        ha="center", va="center", fontsize=7.8, fontweight="bold", color=FG, zorder=5
    )
    ax.text(
        srv["cx"], srv_y + srv_h - 0.365,
        "Mini-PC / Raspberry Pi (Ubuntu 22.04, Python 3.11)",
        ha="center", va="center", fontsize=6.2, color=FG, zorder=5
    )

    bullets = [
        "\u2022 Kolektor pemicu /ping per WAN via API-SSL ($\\Delta t \\approx 6$ s)",
        "\u2022 CUSUM dua arah & ambang adaptif berbasis kondisi operasional",
        "\u2022 Peta aksi SRLG & kuantisasi $Q_N$ (perubahan minimal)",
        "\u2022 Penyimpanan record JSONL & log keputusan",
    ]
    bullet_top = srv_y + 0.64
    bullet_step = 0.165
    for i, line in enumerate(bullets):
        ax.text(
            srv_x + 0.08, bullet_top - i * bullet_step, line,
            ha="left", va="center", fontsize=5.55, color=FG, zorder=5
        )

    sw_t = draw_rbox(ax, test_x, sw_c_y, test_w, sw_c_h, r=0.06, lw=1.05, ls=DASH_LONG)
    ax.text(
        sw_t["cx"], sw_c_y + 0.34, "Switch Uji",
        ha="center", va="center", fontsize=7.35, fontweight="bold", color=FG, zorder=5
    )
    ax.text(
        sw_t["cx"], sw_c_y + 0.15, "Unmanaged Gigabit 5\u20138 port",
        ha="center", va="center", fontsize=6.2, color=FG, zorder=5
    )

    kl_t = draw_rbox(ax, test_x, pel_y, test_w, pel_h, r=0.22, lw=1.05, ls=DASH_LONG)
    ax.text(
        kl_t["cx"], pel_y + 0.295, "Klien Uji (QoS)",
        ha="center", va="center", fontsize=7.35, fontweight="bold", color=FG, zorder=5
    )
    ax.text(
        kl_t["cx"], pel_y + 0.125, "ping, iperf3, speedtest-cli",
        ha="center", va="center", fontsize=6.25, color=FG, zorder=5
    )

    # ------------------------------------------------------------------
    # Connections (orthogonal, clean alignment)
    # ------------------------------------------------------------------
    # WAN1 -> Router (vertical solid)
    draw_line(ax, [wan1["cx"], wan1["cx"]], [wan1["bottom"], rtr["top"]], lw=1.1, ls="-")
    # WAN2 -> Router (vertical solid)
    draw_line(ax, [wan2["cx"], wan2["cx"]], [wan2["bottom"], rtr["top"]], lw=1.1, ls="-")
    # WAN3 -> Router (orthogonal dogleg solid)
    y_jog = (wan3["bottom"] + rtr["top"]) / 2.0
    x_wan3_in = rtr["right"] - 0.34  # 3.30 (cleanly right of WAN2 at 2.697)
    draw_line(
        ax,
        [wan3["cx"], wan3["cx"], x_wan3_in, x_wan3_in],
        [wan3["bottom"], y_jog, y_jog, rtr["top"]],
        lw=1.1, ls="-"
    )

    # Router -> Switch Client (vertical solid)
    draw_line(ax, [sw_c["cx"], sw_c["cx"]], [rtr["bottom"], sw_c["top"]], lw=1.1, ls="-")
    # Switch Client -> Pelanggan (vertical solid)
    draw_line(ax, [sw_c["cx"], sw_c["cx"]], [sw_c["bottom"], pel["top"]], lw=1.1, ls="-")

    # Router <-> Server Controller (vertical dotted control plane)
    x_api = 2.14
    draw_line(ax, [x_api, x_api], [rtr["bottom"], srv["top"]], lw=1.25, ls=DASH_DOT)
    y_api_mid = (rtr["bottom"] + srv["top"]) / 2.0
    ax.text(
        x_api + 0.08, y_api_mid,
        "RouterOS API-SSL\n(baca statistik, /ping, tulis mangle)",
        ha="left", va="center", fontsize=6.05, color=FG, linespacing=1.28, zorder=5
    )

    # Server Controller <-> Lingkungan Uji Terkendali (orthogonal dashed)
    y_srv_out = srv["cy"]
    y_test_in = test_env["cy"]
    draw_line(
        ax,
        [srv["right"], gutter_x, gutter_x, test_env["left"]],
        [y_srv_out, y_srv_out, y_test_in, y_test_in],
        lw=1.05, ls=DASH_LONG
    )

    # Lingkungan Uji -> Switch Uji -> Klien Uji (vertical dashed)
    draw_line(ax, [test_env["cx"], test_env["cx"]], [test_env["bottom"], sw_t["top"]], lw=1.05, ls=DASH_LONG)
    draw_line(ax, [sw_t["cx"], sw_t["cx"]], [sw_t["bottom"], kl_t["top"]], lw=1.05, ls=DASH_LONG)

    # ------------------------------------------------------------------
    # Legend (bottom, 4 clean rows)
    # ------------------------------------------------------------------
    leg_x0 = ML + 0.04
    leg_x1 = ML + 0.44
    leg_tx = leg_x1 + 0.12
    leg_ys = [0.64, 0.46, 0.28, 0.10]
    leg_fs = 6.25

    # Row 1: Solid line
    draw_line(ax, [leg_x0, leg_x1], [leg_ys[0], leg_ys[0]], lw=1.15, ls="-")
    ax.text(
        leg_tx, leg_ys[0],
        "Garis tegas: jalur data produksi WAN / LAN (router MikroTik \u2194 ISP & pelanggan)",
        ha="left", va="center", fontsize=leg_fs, color=FG, zorder=5
    )

    # Row 2: Dotted line
    draw_line(ax, [leg_x0, leg_x1], [leg_ys[1], leg_ys[1]], lw=1.25, ls=DASH_DOT)
    ax.text(
        leg_tx, leg_ys[1],
        "Garis titik: jalur kontrol RouterOS API-SSL (Server Controller \u2194 port MGMT router)",
        ha="left", va="center", fontsize=leg_fs, color=FG, zorder=5
    )

    # Row 3: Dashed line
    draw_line(ax, [leg_x0, leg_x1], [leg_ys[2], leg_ys[2]], lw=1.05, ls=DASH_LONG)
    ax.text(
        leg_tx, leg_ys[2],
        "Garis putus-putus: lingkungan pengujian terkendali (mode bayangan nftables, tc/netem, segmen uji QoS)",
        ha="left", va="center", fontsize=leg_fs, color=FG, zorder=5
    )

    # Row 4: Mini thick-solid & dashed boxes
    bw, bh = 0.17, 0.115
    draw_rbox(ax, leg_x0, leg_ys[3] - bh / 2.0, bw, bh, r=0.025, lw=1.45, ls="-")
    draw_rbox(ax, leg_x0 + bw + 0.06, leg_ys[3] - bh / 2.0, bw, bh, r=0.025, lw=1.0, ls=(0, (3.2, 2.2)))
    ax.text(
        leg_tx, leg_ys[3],
        "Kotak tebal: sistem produksi & kontroler aktif \u00b7 Kotak putus-putus: komponen pengujian pelengkap",
        ha="left", va="center", fontsize=leg_fs, color=FG, zorder=5
    )

    plt.subplots_adjust(left=0, right=1, top=1, bottom=0)
    fig.savefig(OUT_PNG, dpi=600, facecolor=BG, edgecolor="none")
    fig.savefig(OUT_SVG, facecolor=BG, edgecolor="none")
    plt.close(fig)
    print(f"Saved: {OUT_PNG} ({OUT_PNG.stat().st_size:,} bytes)")
    print(f"Saved: {OUT_SVG} ({OUT_SVG.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
