# -*- coding: utf-8 -*-
"""Populate the empty Slide 10 in presentasi_ppt/kasmil_papalia_proposal.pptx
with a native-editable UNHAS-styled visual diagram reproducing the user's
multi-target probing flow (Server Controller -> API-SSL -> Router MikroTik ->
Fiber Optic / Starlink A / Starlink B -> 1.1.1.1 & 8.8.8.8 -> 2 hasil pengamatan
Loss dan RTT -> Total 6 ping per siklus) plus concise classification guide.

Slides 1-9 and Slide 11 are preserved 100% untouched.
"""
import pathlib
import shutil
import sys
from pptx import Presentation
from pptx.enum.dml import MSO_LINE_DASH_STYLE
from pptx.enum.shapes import MSO_CONNECTOR
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

BASE_DIR = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(BASE_DIR))

from restyle_slides_9_12_kasmil import (  # noqa: E402
    C_BLUE,
    C_BLUE_LINE,
    C_BLUE_SOFT,
    C_BORDER,
    C_GOLD_TXT,
    C_NAVY,
    C_ORANGE,
    C_ORANGE_DARK,
    C_ORANGE_LINE,
    C_ORANGE_SOFT,
    C_PANEL,
    C_RED,
    C_RED_SOFT,
    C_SLATE,
    C_SUB_LIGHT,
    C_TEAL,
    C_TEAL_LINE,
    C_TEAL_SOFT,
    C_WHITE,
    FONT_BODY,
    add_arrow_tri,
    add_badge,
    add_line_seg,
    add_num_circle,
    add_panel,
    add_rect,
    add_rich,
    add_text,
    add_unhas_chrome,
    clear_slide,
)

PPT_PATH = BASE_DIR / "kasmil_papalia_proposal.pptx"
FALLBACK_PATH = BASE_DIR / "kasmil_papalia_proposal_slide10.pptx"
SCRATCH_DIR = pathlib.Path(
    r"C:\Users\kasmi\.gemini\antigravity\brain\77f85ab4-cd56-4289-b29a-8710bd848853\scratch"
)
READ_COPY = SCRATCH_DIR / "kasmil_read_s10.pptx"
BACKUP_PATH = SCRATCH_DIR / "kasmil_pre_slide10_probe_backup.pptx"


def add_dashed_seg(slide, x1, y1, x2, y2, *, color=C_TEAL, pt=2.4):
    conn = slide.shapes.add_connector(
        MSO_CONNECTOR.STRAIGHT, Inches(x1), Inches(y1), Inches(x2), Inches(y2)
    )
    conn.line.color.rgb = color
    conn.line.width = Pt(pt)
    conn.line.dash_style = MSO_LINE_DASH_STYLE.DASH
    conn.shadow.inherit = False
    return conn


def build_slide_10_probe(slide):
    clear_slide(slide)
    add_unhas_chrome(
        slide,
        "MEKANISME PROBE MULTI-TARGET PER WAN",
        "Pengambilan data packet loss dan RTT melalui dua target publik (1.1.1.1 & 8.8.8.8) pada setiap antarmuka WAN setiap siklus \u00b16 detik.",
        tag_label="PENJELASAN TEKNIS  /  PENGAMATAN KUALITAS JALUR"
    )

    # ==================================================================
    # PANEL 01 (Left): Native Editable Visual Diagram (faithful to uploaded image)
    # ==================================================================
    p1_l, p1_t, p1_w, p1_h = 0.60, 1.90, 11.40, 8.76
    add_panel(slide, p1_l, p1_t, p1_w, p1_h, "01  |  Diagram Alur Eksekusi Probe (Total 6 Ping per Siklus)")

    in_l = p1_l + 0.30
    in_w = p1_w - 0.60  # 10.80
    cx = p1_l + p1_w / 2.0  # 6.30

    # Inner clean white canvas card inside Panel 01
    add_rect(slide, in_l, 2.72, in_w, 7.72, fill=C_WHITE, line_color=C_BORDER, line_pt=1.25, adj=0.03)

    # 1. Top Box: Server Controller (Siklus ≈ 6 detik)
    sc_w, sc_h = 4.20, 0.94
    sc_l, sc_t = cx - sc_w / 2.0, 2.94
    add_rect(slide, sc_l, sc_t, sc_w, sc_h, fill=C_BLUE, adj=0.14)
    add_rect(slide, sc_l + 0.14, sc_t + 0.04, sc_w - 0.28, 0.07, fill=C_ORANGE, rounded=False)
    add_rich(
        slide, sc_l + 0.16, sc_t + 0.14, sc_w - 0.32, sc_h - 0.20,
        [
            [("Server Controller", FONT_BODY, 18.5, True, False, C_WHITE)],
            [("Siklus \u2248 6 detik", FONT_BODY, 14.5, False, False, C_SUB_LIGHT)],
        ],
        align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE, space_after=2
    )

    # Dashed connector: API-SSL (Server Controller -> Router MikroTik)
    api_y0 = sc_t + sc_h
    api_y1 = 4.46
    add_dashed_seg(slide, cx, api_y0, cx, api_y1 - 0.08, color=C_TEAL, pt=2.5)
    add_arrow_tri(slide, cx, api_y1 - 0.06, w=0.22, h=0.14, direction="down", color=C_TEAL)
    add_badge(slide, cx + 0.22, (api_y0 + api_y1) / 2.0 - 0.17, 1.32, 0.34, "API-SSL", fill=C_TEAL_SOFT, text_color=C_TEAL, size=12.5)

    # 2. Middle Box: Router MikroTik
    rm_w, rm_h = 4.60, 0.86
    rm_l, rm_t = cx - rm_w / 2.0, api_y1
    add_rect(slide, rm_l, rm_t, rm_w, rm_h, fill=C_WHITE, line_color=C_BLUE, line_pt=2.2, adj=0.14)
    add_rich(
        slide, rm_l + 0.16, rm_t + 0.08, rm_w - 0.32, rm_h - 0.16,
        [
            [("Router MikroTik", FONT_BODY, 18.5, True, False, C_NAVY)],
            [("RB1100AHx4 \u00b7 eksekutor /ping per antarmuka WAN", FONT_BODY, 12.2, False, False, C_SLATE)],
        ],
        align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE, space_after=2
    )

    # 3. Three Equal WAN Columns: Fiber Optic | Starlink A | Starlink B
    col_gap = 0.32
    col_margin = 0.26
    col_w = (in_w - 2 * col_margin - 2 * col_gap) / 3.0  # (10.80 - 0.52 - 0.64) / 3 = 3.213
    col_ls = [in_l + col_margin + i * (col_w + col_gap) for i in range(3)]
    col_cxs = [l + col_w / 2.0 for l in col_ls]

    wan_t, wan_h = 5.84, 0.84
    split_y = 5.58
    # Orthogonal tree connector Router -> 3 WANs
    add_line_seg(slide, cx, rm_t + rm_h, cx, split_y, color=C_NAVY, pt=2.0)
    add_line_seg(slide, col_cxs[0], split_y, col_cxs[2], split_y, color=C_NAVY, pt=2.0)
    for wc in col_cxs:
        add_line_seg(slide, wc, split_y, wc, wan_t - 0.06, color=C_NAVY, pt=2.0)
        add_arrow_tri(slide, wc, wan_t - 0.05, w=0.18, h=0.12, direction="down", color=C_NAVY)

    wan_specs = [
        ("Fiber Optic", "ether3-ISP-C", C_BLUE, C_BLUE_SOFT),
        ("Starlink A", "ether1-ISP-A", C_TEAL, C_TEAL_SOFT),
        ("Starlink B", "ether2-ISP-B", C_ORANGE_DARK, C_ORANGE_SOFT),
    ]

    ping_t, ping_h = 7.14, 0.68
    ping_gap = 0.16
    ping_w = (col_w - ping_gap) / 2.0  # 1.526
    res_t, res_h = 8.32, 0.98

    for idx, (wname, iface, accent, bg_c) in enumerate(wan_specs):
        wl = col_ls[idx]
        wcx = col_cxs[idx]
        brd_c = C_ORANGE if idx == 2 else accent

        # WAN Card
        add_rect(slide, wl, wan_t, col_w, wan_h, fill=bg_c, line_color=brd_c, line_pt=1.8, adj=0.14)
        add_rich(
            slide, wl + 0.08, wan_t + 0.08, col_w - 0.16, wan_h - 0.16,
            [
                [(wname, FONT_BODY, 16.8, True, False, C_NAVY)],
                [(iface, FONT_BODY, 11.8, True, False, accent)],
            ],
            align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE, space_after=1
        )

        # Split lines WAN -> 1.1.1.1 & 8.8.8.8
        p1_l_box = wl
        p2_l_box = wl + ping_w + ping_gap
        p1_cx = p1_l_box + ping_w / 2.0
        p2_cx = p2_l_box + ping_w / 2.0
        y_sp_p = 6.92
        add_line_seg(slide, wcx, wan_t + wan_h, wcx, y_sp_p, color=C_SLATE, pt=1.6)
        add_line_seg(slide, p1_cx, y_sp_p, p2_cx, y_sp_p, color=C_SLATE, pt=1.6)
        add_line_seg(slide, p1_cx, y_sp_p, p1_cx, ping_t, color=C_SLATE, pt=1.6)
        add_line_seg(slide, p2_cx, y_sp_p, p2_cx, ping_t, color=C_SLATE, pt=1.6)

        # Two Ping Target Boxes: 1.1.1.1 & 8.8.8.8
        for plb, ip_txt in [(p1_l_box, "1.1.1.1"), (p2_l_box, "8.8.8.8")]:
            sh = add_rect(slide, plb, ping_t, ping_w, ping_h, fill=C_PANEL, line_color=C_BORDER, line_pt=1.4, adj=0.16)
            tf = sh.text_frame
            tf.vertical_anchor = MSO_ANCHOR.MIDDLE
            tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = Inches(0)
            p = tf.paragraphs[0]
            p.alignment = PP_ALIGN.CENTER
            r = p.add_run()
            r.text = ip_txt
            r.font.name = FONT_BODY
            r.font.size = Pt(15.0)
            r.font.bold = True
            r.font.color.rgb = C_NAVY

        # Merge lines 1.1.1.1 & 8.8.8.8 -> 2 hasil pengamatan Loss dan RTT
        y_mg = 8.06
        add_line_seg(slide, p1_cx, ping_t + ping_h, p1_cx, y_mg, color=C_SLATE, pt=1.6)
        add_line_seg(slide, p2_cx, ping_t + ping_h, p2_cx, y_mg, color=C_SLATE, pt=1.6)
        add_line_seg(slide, p1_cx, y_mg, p2_cx, y_mg, color=C_SLATE, pt=1.6)
        add_line_seg(slide, wcx, y_mg, wcx, res_t - 0.06, color=C_TEAL, pt=1.8)
        add_arrow_tri(slide, wcx, res_t - 0.05, w=0.16, h=0.11, direction="down", color=C_TEAL)

        # Result Box: 2 hasil pengamatan Loss dan RTT
        add_rect(slide, wl, res_t, col_w, res_h, fill=C_TEAL_SOFT, line_color=C_TEAL, line_pt=1.6, adj=0.14)
        add_rich(
            slide, wl + 0.12, res_t + 0.10, col_w - 0.24, res_h - 0.20,
            [
                [("2 hasil pengamatan", FONT_BODY, 14.5, True, False, C_NAVY)],
                [("Loss dan RTT", FONT_BODY, 14.5, True, False, C_TEAL)],
            ],
            align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE, space_after=2
        )

    # 4. Bottom Summary Strip: Total 6 ping per siklus
    tot_w, tot_h = 6.40, 0.56
    tot_l, tot_t = cx - tot_w / 2.0, 9.58
    add_rect(slide, tot_l, tot_t, tot_w, tot_h, fill=C_BLUE_SOFT, line_color=C_BLUE, line_pt=1.4, adj=0.35)
    add_rich(
        slide, tot_l + 0.16, tot_t + 0.06, tot_w - 0.32, tot_h - 0.12,
        [[
            ("Total 6 ping per siklus", FONT_BODY, 16.5, True, False, C_BLUE),
            ("   (3 WAN \u00d7 2 target / \u00b16 detik)", FONT_BODY, 13.5, False, False, C_SLATE),
        ]],
        align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE
    )

    # ==================================================================
    # PANEL 02 (Right): Concise Explanation & Pattern Classification
    # ==================================================================
    p2_l, p2_t, p2_w, p2_h = 12.30, 1.90, 6.75, 8.76
    add_panel(slide, p2_l, p2_t, p2_w, p2_h, "02  |  Fungsi & Klasifikasi Pengamatan")

    r_l = p2_l + 0.26
    r_w = p2_w - 0.52  # 6.23

    # Card 1: API-SSL without inline hardware
    c1_t, c1_h = 2.74, 1.66
    add_rect(slide, r_l, c1_t, r_w, c1_h, fill=C_WHITE, line_color=C_BORDER, line_pt=1.25, adj=0.08)
    add_num_circle(slide, r_l + 0.20, c1_t + 0.52, 0.56, "1", fill=C_ORANGE, size=16)
    add_rich(
        slide, r_l + 0.94, c1_t + 0.16, r_w - 1.12, c1_h - 0.30,
        [
            [("Eksekusi /ping via API-SSL", FONT_BODY, 16.2, True, False, C_NAVY)],
            [("Kontroler memicu /ping per antarmuka WAN langsung di MikroTik \u2014 tanpa menyisipkan perangkat di jalur data produksi.", FONT_BODY, 13.6, False, False, C_SLATE)],
        ],
        valign=MSO_ANCHOR.MIDDLE, line_spacing=1.18, space_after=4
    )

    # Card 2: Why 2 targets?
    c2_t, c2_h = 4.58, 1.76
    add_rect(slide, r_l, c2_t, r_w, c2_h, fill=C_WHITE, line_color=C_BORDER, line_pt=1.25, adj=0.08)
    add_num_circle(slide, r_l + 0.20, c2_t + 0.58, 0.56, "2", fill=C_BLUE, size=16)
    add_rich(
        slide, r_l + 0.94, c2_t + 0.16, r_w - 1.12, c2_h - 0.30,
        [
            [("Mengapa 2 Target (1.1.1.1 & 8.8.8.8)?", FONT_BODY, 16.0, True, False, C_NAVY)],
            [("Membedakan gangguan jalur ISP (kedua target buruk bersamaan) dari gangguan pada satu server tujuan saja.", FONT_BODY, 13.6, False, False, C_SLATE)],
        ],
        valign=MSO_ANCHOR.MIDDLE, line_spacing=1.18, space_after=4
    )

    # Card 3: Bad criteria & 2-bit patterns
    c3_t, c3_h = 6.52, 2.02
    add_rect(slide, r_l, c3_t, r_w, c3_h, fill=C_WHITE, line_color=C_BORDER, line_pt=1.25, adj=0.08)
    add_num_circle(slide, r_l + 0.20, c3_t + 0.24, 0.56, "3", fill=C_ORANGE, size=16)
    add_rich(
        slide, r_l + 0.94, c3_t + 0.14, r_w - 1.12, 1.06,
        [
            [("Klasifikasi Pola 2-Bit per WAN", FONT_BODY, 16.0, True, False, C_NAVY)],
            [("Buruk (1) jika packet loss atau RTT > median bergulir (900 s) + 30 ms.", FONT_BODY, 13.4, False, False, C_SLATE)],
        ],
        line_spacing=1.16, space_after=3
    )
    # 3 crisp pattern pills inside bottom of Card 3
    p_y = c3_t + 1.34
    add_badge(slide, r_l + 0.22, p_y, 1.54, 0.44, "00 : Normal", fill=C_BLUE_SOFT, text_color=C_BLUE, size=12.0)
    add_badge(slide, r_l + 1.88, p_y, 2.04, 0.44, "10 / 01 : 1 Target", fill=C_ORANGE_SOFT, text_color=C_ORANGE_DARK, size=12.0)
    add_badge(slide, r_l + 4.04, p_y, 1.98, 0.44, "11 : Jalur Buruk", fill=C_RED_SOFT, text_color=C_RED, size=12.0)

    # Bottom Royal Blue Banner with Orange Accent Strip
    bn_t, bn_h = 8.74, 1.70
    add_rect(slide, r_l, bn_t, r_w, bn_h, fill=C_BLUE, adj=0.08)
    add_rect(slide, r_l + 0.06, bn_t + 0.16, 0.12, bn_h - 0.32, fill=C_ORANGE, rounded=False)
    add_rich(
        slide, r_l + 0.34, bn_t + 0.14, r_w - 0.50, bn_h - 0.26,
        [
            [("ALIRAN KE LAPISAN KEPUTUSAN", FONT_BODY, 12.0, True, False, C_GOLD_TXT)],
            [("Pola (00/01/10/11) \u2192 LLR \u2192 CUSUM 2 Arah", FONT_BODY, 16.2, True, False, C_WHITE)],
            [("Semua hasil probe disimpan sebagai record JSONL setiap siklus \u00b16 detik untuk akumulasi bukti sekuensial.", FONT_BODY, 13.0, False, False, C_SUB_LIGHT)],
        ],
        valign=MSO_ANCHOR.MIDDLE, line_spacing=1.16, space_after=4
    )

    slide.notes_slide.notes_text_frame.text = (
        "Slide ini menjelaskan mekanisme pengamatan kualitas jalur pada loop cepat setiap siklus sekitar 6 detik.\n\n"
        "Server Controller berkomunikasi dengan Router MikroTik melalui RouterOS API-SSL pada port manajemen, "
        "lalu memerintahkan router mengeksekusi /ping keluar secara eksplisit melalui masing-masing antarmuka WAN "
        "(ether3-ISP-C untuk Fiber Optic, ether1-ISP-A untuk Starlink A, dan ether2-ISP-B untuk Starlink B) tanpa "
        "menambah perangkat di jalur data produksi.\n\n"
        "Setiap WAN mengirim ping ke dua target publik independen, yaitu 1.1.1.1 dan 8.8.8.8, sehingga menghasilkan "
        "2 hasil pengamatan packet loss dan RTT per jalur atau total 6 ping per siklus. Penggunaan dua target bertujuan "
        "membedakan gangguan jalur ISP (pola 11, kedua target buruk bersamaan) dari gangguan sesaat pada satu server tujuan "
        "(pola 10 atau 01). Pola 2-bit inilah yang kemudian diubah menjadi LLR dan diakumulasi oleh CUSUM dua arah."
    )


def main():
    if not PPT_PATH.exists():
        raise FileNotFoundError(PPT_PATH)

    SCRATCH_DIR.mkdir(parents=True, exist_ok=True)
    shutil.copy2(PPT_PATH, READ_COPY)
    shutil.copy2(READ_COPY, BACKUP_PATH)
    print(f"Backup saved: {BACKUP_PATH}")

    prs = Presentation(str(READ_COPY))
    if len(prs.slides) < 10:
        raise RuntimeError(f"Expected at least 10 slides, found {len(prs.slides)}")

    # Slide 10 is index 9
    build_slide_10_probe(prs.slides[9])

    try:
        prs.save(str(PPT_PATH))
        print(f"SUCCESS: Populated Slide 10 in {PPT_PATH} (total={len(prs.slides)} slides)")
    except PermissionError:
        prs.save(str(FALLBACK_PATH))
        print(f"LOCKED: {PPT_PATH.name} sedang terbuka di PowerPoint; disimpan ke {FALLBACK_PATH}")


if __name__ == "__main__":
    main()
