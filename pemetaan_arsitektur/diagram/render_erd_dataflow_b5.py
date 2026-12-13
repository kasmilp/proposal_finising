# -*- coding: utf-8 -*-
"""Render B5-portrait 1:1 print-ready (137 x 99 mm @ 600 DPI + SVG) black-and-white
academic ERD / Data Flow diagram (Gambar 9) synchronized 100% with the dual-loop
flowchart (Gambar 11), Subbab 2.5.2, and Tabel 4.

Outputs:
- pemetaan_arsitektur/diagram/erd_dataflow_B5.png (3236x2339 px @ 600 DPI)
- pemetaan_arsitektur/diagram/erd_dataflow_B5.svg (vector)
"""
import pathlib
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

OUT_DIR = pathlib.Path(__file__).resolve().parent
OUT_PNG = OUT_DIR / "erd_dataflow_B5.png"
OUT_SVG = OUT_DIR / "erd_dataflow_B5.svg"

FG = "#000000"
BG = "#FFFFFF"
HDR_BG = "#E8E8E8"

plt.rcParams["font.family"] = "sans-serif"
plt.rcParams["font.sans-serif"] = ["Arial", "DejaVu Sans", "Liberation Sans"]
plt.rcParams["svg.fonttype"] = "none"

# Exact B5 portrait printable width: 137 mm (5.3937 in) x height 100 mm (3.937 in)
FIG_W = 5.3937
FIG_H = 3.9370


def draw_entity(ax, x, y, w, h, title, fields, hdr_h=0.24, title_fs=7.2, body_fs=6.5, lw=0.95):
    """Draw a clean academic ERD entity box with shaded header and left-aligned fields.
    (x, y) is bottom-left corner."""
    # Outer white box
    ax.add_patch(Rectangle((x, y), w, h, facecolor=BG, edgecolor=FG, linewidth=lw, zorder=3))
    # Header bar
    ax.add_patch(Rectangle((x, y + h - hdr_h), w, hdr_h, facecolor=HDR_BG, edgecolor=FG, linewidth=lw, zorder=4))
    ax.text(
        x + w / 2.0, y + h - hdr_h / 2.0, title,
        ha="center", va="center", fontsize=title_fs, fontweight="bold", color=FG, zorder=5
    )
    # Fields evenly distributed inside body area
    body_top = y + h - hdr_h - 0.07
    body_bot = y + 0.07
    n = len(fields)
    if n == 1:
        ys = [(body_top + body_bot) / 2.0]
    else:
        step = (body_top - body_bot) / (n - 1)
        ys = [body_top - i * step for i in range(n)]
    for fy, line in zip(ys, fields):
        ax.text(
            x + 0.07, fy, line,
            ha="left", va="center", fontsize=body_fs, color=FG, zorder=5
        )
    return {
        "x": x, "y": y, "w": w, "h": h,
        "cx": x + w / 2.0, "cy": y + h / 2.0,
        "left": x, "right": x + w, "bottom": y, "top": y + h,
    }


def draw_crows_foot_one(ax, x, y, direction="right", lw=0.88):
    """Draw the 'one' tick mark (|) near the parent edge."""
    d = 0.065
    t = 0.06
    if direction == "right":
        ax.plot([x + d, x + d], [y - t, y + t], color=FG, linewidth=lw, zorder=6)
    elif direction == "left":
        ax.plot([x - d, x - d], [y - t, y + t], color=FG, linewidth=lw, zorder=6)
    elif direction == "up":
        ax.plot([x - t, x + t], [y + d, y + d], color=FG, linewidth=lw, zorder=6)


def draw_crows_foot_many(ax, x, y, approach="left", lw=0.88):
    """Draw standard orthogonal crow's foot (<) touching target box edge at (x, y)."""
    span = 0.085
    half = 0.068
    if approach == "left":
        # Line comes from left -> right into edge at x
        ax.plot([x - span, x], [y, y + half], color=FG, linewidth=lw, zorder=6)
        ax.plot([x - span, x], [y, y - half], color=FG, linewidth=lw, zorder=6)
    elif approach == "top":
        # Line comes from top -> down into edge at y
        ax.plot([x, x - half], [y + span, y], color=FG, linewidth=lw, zorder=6)
        ax.plot([x, x + half], [y + span, y], color=FG, linewidth=lw, zorder=6)


def draw_dashed_arrow(ax, pts, lw=0.92, zorder=4):
    if len(pts) > 2:
        xs = [p[0] for p in pts[:-1]]
        ys = [p[1] for p in pts[:-1]]
        ax.plot(xs, ys, color=FG, linewidth=lw, linestyle=(0, (4.5, 3.0)), solid_joinstyle="miter", zorder=zorder)
    ax.annotate(
        "",
        xy=pts[-1],
        xytext=pts[-2],
        arrowprops=dict(
            arrowstyle="-|>,head_length=0.45,head_width=0.25",
            color=FG,
            lw=lw,
            linestyle=(0, (4.5, 3.0)),
            shrinkA=0,
            shrinkB=0,
        ),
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
    # ENTITIES — 3 spacious columns for true B5 print legibility
    # ------------------------------------------------------------------
    # Col 1: link (master)
    e_link = draw_entity(
        ax, 0.04, 1.18, 1.24, 1.56,
        "link",
        [
            "PK link_id",
            "nama (FO, SL-A, SL-B)",
            "interface (ether1–3)",
            "srlg_grup",
            "kapasitas_nominal",
            "bucket_nominal",
        ],
    )

    # Col 2: probe (top), connection_stock (mid), calibration (bottom)
    e_probe = draw_entity(
        ax, 1.66, 2.66, 1.66, 0.96,
        "probe (record)",
        [
            "timestamp, siklus_k",
            "FK link_id, target_g",
            "rtt_ms, success (tiap ≈6 s)",
            "rtt_median_W (W = 900 s)",
            "bad (0 / 1)",
        ],
    )

    e_stock = draw_entity(
        ax, 1.66, 1.38, 1.66, 1.08,
        "connection_stock (record)",
        [
            "timestamp, FK link_id",
            "total, by_mark (tiap 120 s)",
            "beban_trafik B(t), laju_baru λ",
            "umur L = K/λ, param. (G, ν)",
            "headroom H",
        ],
    )

    e_cal = draw_entity(
        ax, 1.66, 0.36, 1.66, 0.82,
        "calibration",
        [
            "versi, FK link_id",
            "q0_00, q0_10, q0_01, q0_11",
            "p1, periode_label",
        ],
    )

    # Col 3: cusum_state (upper), decision_log (lower)
    e_cusum = draw_entity(
        ax, 3.88, 2.02, 1.47, 1.24,
        "cusum_state",
        [
            "timestamp, siklus_k",
            "FK link_id",
            "pola_y (00/01/10/11), llr",
            "S_down, S_up",
            "h_down, h_up (aktif)",
            "status (SEHAT / DIEVAKUASI)",
        ],
        body_fs=6.3,
    )

    e_dec = draw_entity(
        ax, 3.88, 0.36, 1.47, 1.12,
        "decision_log",
        [
            "timestamp, siklus_k",
            "pemicu (link, arah)",
            "bobot_target w (SRLG)",
            "bucket_map lama / baru",
            "ditulis (ya / tidak)",
        ],
        body_fs=6.3,
    )

    # ------------------------------------------------------------------
    # ERD 1-TO-MANY RELATIONS (Solid orthogonal lines + crow's foot)
    # ------------------------------------------------------------------
    # Shared bus X between Col 1 (1.28) and Col 2 (1.66)
    bus_x = 1.46

    # 1) link -> probe (1:N)
    y_l_probe = 2.42
    ax.plot([e_link["right"], bus_x, bus_x, e_probe["left"]],
            [y_l_probe, y_l_probe, e_probe["cy"], e_probe["cy"]],
            color=FG, linewidth=0.88, zorder=2)
    draw_crows_foot_one(ax, e_link["right"], y_l_probe, "right")
    draw_crows_foot_many(ax, e_probe["left"], e_probe["cy"], "left")

    # 2) link -> connection_stock (1:N)
    y_l_stock = 1.92
    ax.plot([e_link["right"], e_stock["left"]],
            [y_l_stock, y_l_stock],
            color=FG, linewidth=0.88, zorder=2)
    draw_crows_foot_one(ax, e_link["right"], y_l_stock, "right")
    draw_crows_foot_many(ax, e_stock["left"], y_l_stock, "left")

    # 3) link -> calibration (1:N)
    y_l_cal = 1.44
    ax.plot([e_link["right"], bus_x, bus_x, e_cal["left"]],
            [y_l_cal, y_l_cal, e_cal["cy"], e_cal["cy"]],
            color=FG, linewidth=0.88, zorder=2)
    draw_crows_foot_one(ax, e_link["right"], y_l_cal, "right")
    draw_crows_foot_many(ax, e_cal["left"], e_cal["cy"], "left")

    # 4) link -> cusum_state (1:N) routed cleanly along top rail (ZERO crossings!)
    top_y = 3.80
    ax.plot([e_link["cx"], e_link["cx"], e_cusum["cx"], e_cusum["cx"]],
            [e_link["top"], top_y, top_y, e_cusum["top"]],
            color=FG, linewidth=0.88, zorder=2)
    draw_crows_foot_one(ax, e_link["cx"], e_link["top"], "up")
    draw_crows_foot_many(ax, e_cusum["cx"], e_cusum["top"], "top")

    # ------------------------------------------------------------------
    # DATA FLOW & DECISION TRIGGER ARROWS (Dashed orthogonal, 0 overlaps!)
    # ------------------------------------------------------------------
    # 1) probe -> cusum_state (ringkas per siklus): stays in y = 2.94 .. 3.14
    y_c_top = 2.94
    draw_dashed_arrow(ax, [
        (e_probe["right"], e_probe["cy"]),
        (3.58, e_probe["cy"]),
        (3.58, y_c_top),
        (e_cusum["left"], y_c_top),
    ])
    ax.text(3.59, 3.20, "ringkas\nper siklus", ha="center", va="bottom",
            fontsize=5.9, color=FG, linespacing=1.10, zorder=6)

    # 2) connection_stock -> cusum_state (ambang loop lambat): stays in y = 2.34 .. 2.56
    y_c_mid = 2.56
    draw_dashed_arrow(ax, [
        (e_stock["right"], 2.34),
        (3.52, 2.34),
        (3.52, y_c_mid),
        (e_cusum["left"], y_c_mid),
    ])
    ax.text(3.60, 2.63, "ambang\n(loop lambat)", ha="center", va="bottom",
            fontsize=5.7, color=FG, linespacing=1.08, zorder=6)

    # 3) calibration -> cusum_state (q0 -> l): stays strictly below y = 2.20
    y_c_bot = 2.18
    draw_dashed_arrow(ax, [
        (e_cal["right"], e_cal["cy"]),
        (3.62, e_cal["cy"]),
        (3.62, y_c_bot),
        (e_cusum["left"], y_c_bot),
    ])
    ax.text(3.62, 1.42, r"$q_0 \rightarrow \ell$", ha="center", va="center",
            fontsize=6.5, color=FG,
            bbox=dict(facecolor=BG, edgecolor="none", pad=1.2), zorder=6)

    # 4) cusum_state -> decision_log (transisi)
    draw_dashed_arrow(ax, [
        (e_cusum["cx"], e_cusum["bottom"]),
        (e_dec["cx"], e_dec["top"]),
    ])
    ax.text(e_cusum["cx"] + 0.08, (e_cusum["bottom"] + e_dec["top"]) / 2.0,
            "transisi status", ha="left", va="center",
            fontsize=6.0, style="italic", color=FG, zorder=6)

    # ------------------------------------------------------------------
    # COMPACT LEGEND AT BOTTOM (using drawn mini symbols, 0 missing glyphs!)
    # ------------------------------------------------------------------
    ly = 0.13
    # Solid 1:N sample line
    ax.plot([0.36, 0.72], [ly, ly], color=FG, linewidth=0.90, zorder=5)
    ax.plot([0.41, 0.41], [ly - 0.04, ly + 0.04], color=FG, linewidth=0.90, zorder=5)
    ax.plot([0.65, 0.72], [ly, ly + 0.045], color=FG, linewidth=0.90, zorder=5)
    ax.plot([0.65, 0.72], [ly, ly - 0.045], color=FG, linewidth=0.90, zorder=5)
    ax.text(0.79, ly, "Relasi entitas satu-ke-banyak (1:N)",
            ha="left", va="center", fontsize=6.0, style="italic", color=FG)

    # Dashed arrow sample
    draw_dashed_arrow(ax, [(2.88, ly), (3.26, ly)], lw=0.90)
    ax.text(3.33, ly, "Aliran data dan pemicu keputusan",
            ha="left", va="center", fontsize=6.0, style="italic", color=FG)

    plt.subplots_adjust(left=0, right=1, top=1, bottom=0)
    fig.savefig(OUT_PNG, dpi=600, facecolor=BG)
    fig.savefig(OUT_SVG, facecolor=BG)
    plt.close(fig)
    print(f"Saved B5 ERD PNG ({OUT_PNG.stat().st_size:,} bytes) and SVG ({OUT_SVG.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
