# -*- coding: utf-8 -*-
"""Append (or idempotently update) Slide 13 (Studi Kasus Data Sampel Nyata) and
Slide 14 (Posisi Kontribusi & Rancangan Uji Banding) in
presentasi_ppt/kasmil_papalia_proposal.pptx, matching the exact UNHAS Slide 1-12 theme.

Slides 1-12 are left 100% untouched.
"""
import pathlib
import shutil
import sys
from pptx import Presentation
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

BASE_DIR = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(BASE_DIR))

from restyle_slides_9_12_kasmil import (  # noqa: E402
    ASSET_DIR,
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
    C_RED_LINE,
    C_RED_SOFT,
    C_SLATE,
    C_SUB_LIGHT,
    C_WHITE,
    FONT_BODY,
    add_arrow_tri,
    add_badge,
    add_panel,
    add_rect,
    add_rich,
    add_text,
    add_unhas_chrome,
    clear_slide,
)

PPT_PATH = BASE_DIR / "kasmil_papalia_proposal.pptx"
FALLBACK_PATH = BASE_DIR / "kasmil_papalia_proposal_14slide.pptx"
SCRATCH_DIR = pathlib.Path(
    r"C:\Users\kasmi\.gemini\antigravity\brain\77f85ab4-cd56-4289-b29a-8710bd848853\scratch"
)
READ_COPY = SCRATCH_DIR / "kasmil_read_13_14.pptx"
BACKUP_PATH = SCRATCH_DIR / "kasmil_pre_add_13_14_backup.pptx"


# ======================================================================
# SLIDE 13: STUDI KASUS DATA SAMPEL NYATA (STARLINK A · 13 NOV 2026)
# ======================================================================
def build_slide_13(slide):
    clear_slide(slide)
    add_unhas_chrome(
        slide,
        "STUDI KASUS: DATA SAMPEL NYATA (STARLINK A)",
        "Jejak perhitungan aktual sampel /ping (1.1.1.1 & 8.8.8.8) hingga akumulasi CUSUM dua arah dan perbandingan 3 aturan pada 1.301 siklus.",
        tag_label="STUDI KASUS  /  DATA EMPIRIS PRA-PENELITIAN (13 NOV 2026)"
    )

    # ------------------------------------------------------------------
    # PANEL 01 (Left): Zoomed Real Samples (k=5..17) + 4 Step Cards
    # ------------------------------------------------------------------
    p1_l, p1_t, p1_w, p1_h = 0.60, 1.90, 10.65, 8.76
    add_panel(slide, p1_l, p1_t, p1_w, p1_h, "01  |  Jejak Sampel Nyata & Akumulasi CUSUM (05:05:00 \u2013 05:06:12 WITA)")

    in_l = p1_l + 0.28
    in_w = p1_w - 0.56  # 10.09

    # Embedded zoomed real-sample chart
    ch_t = 2.72
    ch_h = 4.66
    add_rect(slide, in_l, ch_t, in_w, ch_h, fill=C_WHITE, line_color=C_BORDER, line_pt=1.25, adj=0.03)
    img1 = ASSET_DIR / "chart_studi_kasus_sampel_nyata.png"
    pw1 = 9.86
    ph1 = pw1 * (4.45 / 9.8)  # 4.477
    slide.shapes.add_picture(
        str(img1),
        Inches(in_l + (in_w - pw1) / 2.0),
        Inches(ch_t + (ch_h - ph1) / 2.0),
        width=Inches(pw1), height=Inches(ph1)
    )

    # Bottom 2x2 grid of real milestone cards
    g_gap_x = 0.21
    g_gap_y = 0.16
    gw = (in_w - g_gap_x) / 2.0  # 4.94
    gh = 1.36
    gy0 = 7.56

    steps_13 = [
        (
            0, 0, C_WHITE, C_BORDER, C_ORANGE, C_ORANGE_SOFT, C_ORANGE_DARK,
            "1 \u00b7 k=7\u20139 (05:05:12\u201324)", "Akumulasi awal",
            [
                [("RTT lonjak ", FONT_BODY, 13.0, False, False, C_NAVY),
                 ("88\u2013108 ms + packet loss", FONT_BODY, 13.0, True, False, C_RED),
                 (" \u2192 pola 11 (+3,63).", FONT_BODY, 13.0, False, False, C_NAVY)],
                [("S\u2193 naik: 3,63 \u2192 7,26 \u2192 ", FONT_BODY, 13.0, False, False, C_SLATE),
                 ("10,89 (< h\u2193=12,0)", FONT_BODY, 13.0, True, False, C_NAVY),
                 (" \u2192 tahan alarm prematur.", FONT_BODY, 13.0, False, False, C_SLATE)],
            ]
        ),
        (
            1, 0, C_WHITE, C_BORDER, C_BLUE, C_BLUE_SOFT, C_BLUE,
            "2 \u00b7 k=10\u201314 (05:05:30\u201354)", "Memori bukti",
            [
                [("5 siklus membaik sesaat (pola 00/01, LLR = ", FONT_BODY, 13.0, False, False, C_NAVY),
                 ("\u22120,288", FONT_BODY, 13.0, True, False, C_BLUE),
                 (").", FONT_BODY, 13.0, False, False, C_NAVY)],
                [("S\u2193 hanya susut ke ", FONT_BODY, 13.0, False, False, C_SLATE),
                 ("9,45", FONT_BODY, 13.0, True, False, C_BLUE),
                 (" (sedangkan k-sampel langsung reset & pulih!).", FONT_BODY, 13.0, False, False, C_SLATE)],
            ]
        ),
        (
            0, 1, C_WHITE, C_RED_LINE, C_RED, C_RED_SOFT, C_RED,
            "3 \u00b7 k=15 (05:06:00)", "Ambang terlampaui",
            [
                [("RTT lonjak lagi: ", FONT_BODY, 13.0, False, False, C_NAVY),
                 ("90,3 ms & 97,9 ms", FONT_BODY, 13.0, True, False, C_RED),
                 (" \u2192 pola 11 (+3,63).", FONT_BODY, 13.0, False, False, C_NAVY)],
                [("S\u2193 = 9,45 + 3,63 = ", FONT_BODY, 13.0, False, False, C_NAVY),
                 ("13,08 \u2265 12,0 \u2192 EVAKUASI!", FONT_BODY, 13.0, True, False, C_RED)],
            ]
        ),
        (
            1, 1, C_BLUE, C_BLUE, C_ORANGE, C_ORANGE, C_NAVY,
            "4 \u00b7 Aksi PCC + SRLG", "Rasio 1:1:1 \u2192 2:0:1",
            [
                [("Bucket 3/1 (SL-A) dialihkan ke ", FONT_BODY, 13.0, False, False, C_SUB_LIGHT),
                 ("FO (hindari SL-B SRLG)", FONT_BODY, 13.0, True, False, C_WHITE),
                 (".", FONT_BODY, 13.0, False, False, C_SUB_LIGHT)],
                [("Hanya berlaku untuk ", FONT_BODY, 13.0, False, False, C_SUB_LIGHT),
                 ("koneksi baru", FONT_BODY, 13.0, True, False, C_GOLD_TXT),
                 ("; sesi lama tetap di NAT awal.", FONT_BODY, 13.0, False, False, C_SUB_LIGHT)],
            ]
        ),
    ]

    for col_i, row_i, bg_c, brd_c, bar_c, bdg_bg, bdg_tc, head, tag, paras in steps_13:
        cl = in_l + col_i * (gw + g_gap_x)
        ct = gy0 + row_i * (gh + g_gap_y)
        is_dark = (bg_c == C_BLUE)
        add_rect(slide, cl, ct, gw, gh, fill=bg_c, line_color=brd_c, line_pt=1.35, adj=0.08)
        add_rect(slide, cl + 0.04, ct + 0.12, 0.09, gh - 0.24, fill=bar_c, rounded=False)
        add_text(
            slide, cl + 0.22, ct + 0.10, gw - 1.85, 0.32, head,
            font=FONT_BODY, size=14.0, bold=True, color=C_GOLD_TXT if is_dark else C_NAVY
        )
        add_badge(slide, cl + gw - 1.62, ct + 0.11, 1.50, 0.28, tag, fill=bdg_bg, text_color=bdg_tc, size=10.6)
        add_rich(slide, cl + 0.22, ct + 0.44, gw - 0.34, gh - 0.50, paras, line_spacing=1.15, space_after=3)

    # ------------------------------------------------------------------
    # PANEL 02 (Right): Full 13 Nov Session (1,301 Cycles) Comparison
    # ------------------------------------------------------------------
    p2_l, p2_t, p2_w, p2_h = 11.55, 1.90, 7.50, 8.76
    add_panel(slide, p2_l, p2_t, p2_w, p2_h, "02  |  Uji pada Sesi Penuh 13 Nov (1.301 Siklus)")

    in2_l = p2_l + 0.26
    in2_w = p2_w - 0.52  # 6.98

    # Full 4-track real-data chart
    ch2_t = 2.72
    ch2_h = 5.26
    add_rect(slide, in2_l, ch2_t, in2_w, ch2_h, fill=C_WHITE, line_color=C_BORDER, line_pt=1.25, adj=0.03)
    img2 = ASSET_DIR / "chart_studi_kasus_full_13nov.png"
    pw2 = 6.76
    ph2 = pw2 * (5.15 / 6.9)  # 5.045
    slide.shapes.add_picture(
        str(img2),
        Inches(in2_l + (in2_w - pw2) / 2.0),
        Inches(ch2_t + (ch2_h - ph2) / 2.0),
        width=Inches(pw2), height=Inches(ph2)
    )

    # Bottom Royal Blue Synthesis Banner
    bn_t = 8.16
    bn_h = 2.28
    add_rect(slide, in2_l, bn_t, in2_w, bn_h, fill=C_BLUE, adj=0.07)
    add_rect(slide, in2_l + 0.06, bn_t + 0.16, 0.12, bn_h - 0.32, fill=C_ORANGE, rounded=False)
    add_rich(
        slide, in2_l + 0.32, bn_t + 0.14, in2_w - 0.48, bn_h - 0.26,
        [
            [("HASIL REPLAY DATA NYATA (STARLINK A \u00b7 13 NOV)", FONT_BODY, 11.8, True, False, C_GOLD_TXT)],
            [("Flapping turun 95% (42 \u2192 2\u00d7) dibanding k-sampel & 83% (12 \u2192 2\u00d7) dibanding CUSUM simetris.", FONT_BODY, 14.8, True, False, C_WHITE)],
            [("\u2022 Asimetris mengevakuasi 05:06:00 & pulih stabil 07:15:54 tanpa pulih prematur di tengah gangguan.", FONT_BODY, 12.6, False, False, C_SUB_LIGHT)],
            [("\u2022 Kalibrasi Tabel 5 & 6: q\u2080(11)=0,00674; \u2113(11)=+3,63; \u2113(lain)=\u22120,288; \u0394t=6 dtk (Kolektor_Baseline).", FONT_BODY, 11.8, False, True, C_SUB_LIGHT)],
        ],
        valign=MSO_ANCHOR.MIDDLE, line_spacing=1.18, space_after=5
    )

    slide.notes_slide.notes_text_frame.text = (
        "Slide ini memperlihatkan studi kasus menggunakan data sampel nyata hasil rekaman Kolektor Baseline "
        "pada jalur Starlink A (ether1-ISP-A) tanggal 13 November 2026 pukul 05:04 hingga 07:17 WITA (1.301 siklus).\n\n"
        "Di panel kiri kita perbesar 13 siklus awal (05:05:00–05:06:12). Pada siklus k=7 hingga k=9 terjadi lonjakan RTT "
        "88–108 ms disertai packet loss (pola 11, LLR +3,63) sehingga statistik S↓ naik menjadi 10,89. Pada k=10 sampai k=14 "
        "terjadi lima siklus normal sesaat: aturan k-sampel langsung mereset hitungan dan pulih prematur (berosilasi 3 kali dalam 1 menit), "
        "sedangkan CUSUM menyimpan memori bukti sehingga S↓ hanya menyusut tipis menjadi 9,45. Begitu pola 11 muncul lagi di k=15 (05:06:00), "
        "S↓ menembus 13,08 ≥ 12,0 dan melakukan satu evakuasi bersih — memindahkan bucket 3/1 ke Fiber Optic (rasio 2:0:1) tanpa mengganggu koneksi lama.\n\n"
        "Di panel kanan, sepanjang 2,17 jam rekaman penuh, k-sampel mengalami 42 perubahan status (flapping ekstrem) dan CUSUM simetris 12 perubahan, "
        "sedangkan histeresis asimetris sekuensial hanya melakukan 2 transisi bersih: 1× evakuasi dan 1× pemulihan stabil."
    )


# ======================================================================
# SLIDE 14: POSISI KONTRIBUSI ILMIAH & RANCANGAN UJI BANDING
# ======================================================================
def build_slide_14(slide):
    clear_slide(slide)
    add_unhas_chrome(
        slide,
        "POSISI KONTRIBUSI & RANCANGAN UJI BANDING",
        "Pemisahan tegas antara landasan teori, 3 kontribusi ilmiah utama, peran aktuator PCC, serta matriks uji banding 4 skenario (A\u2013D) dan H1\u2013H2.",
        tag_label="KONTRIBUSI PENELITIAN  /  MATRIKS UJI BANDING (TABEL 8 & 9)"
    )

    # ------------------------------------------------------------------
    # PANEL 01 (Left): Where is the Research Contribution? (3-Layer Stack)
    # ------------------------------------------------------------------
    p1_l, p1_t, p1_w, p1_h = 0.60, 1.90, 7.90, 8.76
    add_panel(slide, p1_l, p1_t, p1_w, p1_h, "01  |  Di Mana Letak Kontribusi Ilmiahnya?")

    in_l = p1_l + 0.26
    in_w = p1_w - 0.52  # 7.38
    cx1 = p1_l + p1_w / 2.0

    # Layer 1: Landasan Teori (Not Novelty)
    l1_t, l1_h = 2.72, 1.32
    add_rect(slide, in_l, l1_t, in_w, l1_h, fill=C_WHITE, line_color=C_BORDER, line_pt=1.25, adj=0.08)
    add_rect(slide, in_l + 0.04, l1_t + 0.14, 0.10, l1_h - 0.28, fill=C_SLATE, rounded=False)
    add_text(slide, in_l + 0.24, l1_t + 0.12, 4.6, 0.34, "LANDASAN TEORI", font=FONT_BODY, size=14.8, bold=True, color=C_SLATE)
    add_badge(slide, in_l + in_w - 1.98, l1_t + 0.12, 1.84, 0.30, "Fondasi (Bukan Novelty)", fill=C_PANEL, text_color=C_SLATE, size=10.5)
    add_rich(
        slide, in_l + 0.24, l1_t + 0.48, in_w - 0.40, 0.78,
        [
            [("CUSUM dua arah ", FONT_BODY, 13.4, True, False, C_NAVY),
             ("(Page, 1954; Lorden, 1971)", FONT_BODY, 13.0, False, True, C_SLATE),
             (", histeresis dasar, & konsep SRLG.", FONT_BODY, 13.4, False, False, C_NAVY)],
            [("Peran: mesin akumulasi bukti sekuensial dan pemetaan grup risiko bersama.", FONT_BODY, 12.8, False, False, C_SLATE)],
        ],
        line_spacing=1.15, space_after=2
    )

    add_arrow_tri(slide, cx1, 4.18, w=0.28, h=0.16, direction="down", color=C_BLUE)

    # Layer 2: KONTRIBUSI UTAMA (3 Novelties — Highlighted!)
    l2_t, l2_h = 4.32, 3.82
    add_rect(slide, in_l, l2_t, in_w, l2_h, fill=C_BLUE_SOFT, line_color=C_BLUE, line_pt=2.2, adj=0.04)
    add_text(slide, in_l + 0.22, l2_t + 0.12, 4.8, 0.36, "KONTRIBUSI UTAMA PENELITIAN", font=FONT_BODY, size=15.4, bold=True, color=C_BLUE)
    add_badge(slide, in_l + in_w - 1.78, l2_t + 0.13, 1.60, 0.32, "INTI NOVELTY", fill=C_ORANGE, text_color=C_WHITE, size=11.0)

    k_items = [
        ("K1", "Model Komitmen Per-Koneksi (NAT/Conntrack)",
         "Memasukkan dampak tambatan sesi (\u03bb, umur L, sisa gangguan G) secara eksplisit ke biaya keputusan."),
        ("K2", "Penurunan Ambang Asimetris Adaptif (h\u2193, h\u2191)",
         "Menurunkan ambang analitis dari fungsi objektif & headroom H (bukan rasio heuristik tetap 4\u00d7/8\u00d7)."),
        ("K3", "Validasi Bertahap & Agnostik Perangkat",
         "Validasi Replay \u2192 Shadow \u2192 Aktif; model independen merek (RouterOS PCC & Linux nftables)."),
    ]
    ky = l2_t + 0.56
    kh = 0.96
    kgap = 0.11
    for code, title, desc in k_items:
        add_rect(slide, in_l + 0.18, ky, in_w - 0.36, kh, fill=C_WHITE, line_color=C_BLUE_LINE, line_pt=1.15, adj=0.09)
        add_badge(slide, in_l + 0.30, ky + 0.28, 0.56, 0.38, code, fill=C_BLUE, text_color=C_WHITE, size=12.5)
        add_rich(
            slide, in_l + 0.98, ky + 0.08, in_w - 1.28, kh - 0.14,
            [
                [(title, FONT_BODY, 13.6, True, False, C_NAVY)],
                [(desc, FONT_BODY, 12.4, False, False, C_SLATE)],
            ],
            valign=MSO_ANCHOR.MIDDLE, line_spacing=1.14, space_after=2
        )
        ky += kh + kgap

    add_arrow_tri(slide, cx1, 8.28, w=0.28, h=0.16, direction="down", color=C_ORANGE)

    # Layer 3: Studi Kasus Aktuator (Not Primary Contribution)
    l3_t, l3_h = 8.42, 1.24
    add_rect(slide, in_l, l3_t, in_w, l3_h, fill=C_ORANGE_SOFT, line_color=C_ORANGE, line_pt=1.4, adj=0.08)
    add_rect(slide, in_l + 0.04, l3_t + 0.14, 0.10, l3_h - 0.28, fill=C_ORANGE, rounded=False)
    add_text(slide, in_l + 0.24, l3_t + 0.10, 4.6, 0.32, "STUDI KASUS AKTUATOR", font=FONT_BODY, size=14.4, bold=True, color=C_ORANGE_DARK)
    add_badge(slide, in_l + in_w - 1.98, l3_t + 0.11, 1.84, 0.28, "Implementasi & Uji", fill=C_WHITE, text_color=C_ORANGE_DARK, size=10.5)
    add_rich(
        slide, in_l + 0.24, l3_t + 0.44, in_w - 0.40, 0.72,
        [
            [("PCC Router MikroTik (API-SSL)", FONT_BODY, 13.2, True, False, C_NAVY),
             (" + pembanding ", FONT_BODY, 13.2, False, False, C_NAVY),
             ("Linux nftables (jhash)", FONT_BODY, 13.2, True, False, C_NAVY),
             (".", FONT_BODY, 13.2, False, False, C_NAVY)],
            [("Bukan algoritma hash baru; hanya eksekutor rasio koneksi baru tanpa migrasi sesi aktif.", FONT_BODY, 12.4, False, False, C_SLATE)],
        ],
        line_spacing=1.14, space_after=2
    )

    # Bottom Royal Blue Anchor Strip
    add_rect(slide, in_l, 9.80, in_w, 0.66, fill=C_BLUE, adj=0.14)
    add_text(
        slide, in_l + 0.16, 9.84, in_w - 0.32, 0.58,
        "Letak Novelty (Gambar 11): Kopling Loop Lambat (Headroom H) \u2192 Ambang (h\u2193, h\u2191) \u2192 Loop Cepat (CUSUM)",
        font=FONT_BODY, size=12.4, bold=True, color=C_WHITE, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE
    )

    # ------------------------------------------------------------------
    # PANEL 02 (Right): Benchmark Matrix (Tabel 8) + Pipeline + H1 & H2
    # ------------------------------------------------------------------
    p2_l, p2_t, p2_w, p2_h = 8.80, 1.90, 10.25, 8.76
    add_panel(slide, p2_l, p2_t, p2_w, p2_h, "02  |  Matriks Uji Banding (Tabel 8) & Pengujian Hipotesis (Tabel 9)")

    in2_l = p2_l + 0.28
    in2_w = p2_w - 0.56  # 9.69

    # Visual Comparison Matrix (5 rows: Header + A, B, C, D)
    col_ws = [1.80, 3.25, 1.38, 1.24, 2.02]  # sum = 9.69
    col_xs = [in2_l]
    for cw in col_ws[:-1]:
        col_xs.append(col_xs[-1] + cw)

    # Table Header
    hdr_t, hdr_h = 2.72, 0.54
    add_rect(slide, in2_l, hdr_t, in2_w, hdr_h, fill=C_NAVY, rounded=False)
    headers = ["Skenario", "Kebijakan Keputusan", "Bukti LLR", "Adaptif H", "Peran Uji Banding"]
    for cx, cw, htxt in zip(col_xs, col_ws, headers):
        al = PP_ALIGN.CENTER if htxt in ("Bukti LLR", "Adaptif H") else PP_ALIGN.LEFT
        pad = 0.04 if al == PP_ALIGN.CENTER else 0.12
        add_text(slide, cx + pad, hdr_t + 0.06, cw - 2 * pad, hdr_h - 0.12, htxt,
                 font=FONT_BODY, size=13.2, bold=True, color=C_WHITE, align=al, valign=MSO_ANCHOR.MIDDLE)

    rows_data = [
        ("A \u00b7 Baseline", "PCC statis rasio tetap 1:1:1 (eksisting)", "Tidak", "Tidak", "Pembanding H2", C_WHITE, C_BORDER, C_SLATE, False),
        ("B \u00b7 Heuristik", "Histeresis k-sampel berturut (k=3)", "Tidak", "Tidak", "Pembanding H1", C_PANEL, C_BORDER, C_RED, False),
        ("C \u00b7 Sekuensial", "CUSUM dua arah simetris (h\u2191 = h\u2193)", "Ya", "Tidak", "Pembanding H1", C_WHITE, C_BORDER, C_ORANGE_DARK, False),
        ("D \u00b7 Usulan", "Histeresis asimetris adaptif + SRLG + Q\u2099", "Ya (2 arah)", "Ya (dari H)", "Kandidat H1 & H2", C_BLUE_SOFT, C_BLUE, C_BLUE, True),
    ]
    ry = hdr_t + hdr_h + 0.06
    rh = 0.72
    rgap = 0.07
    for scen, pol, llr_s, adp_s, role, rbg, rbrd, sc_c, is_usulan in rows_data:
        lw = 1.9 if is_usulan else 1.0
        add_rect(slide, in2_l, ry, in2_w, rh, fill=rbg, line_color=rbrd, line_pt=lw, adj=0.10)
        vals = [
            (scen, sc_c, True, PP_ALIGN.LEFT),
            (pol, C_NAVY, is_usulan, PP_ALIGN.LEFT),
            (llr_s, C_BLUE if llr_s.startswith("Ya") else C_SLATE, is_usulan or llr_s.startswith("Ya"), PP_ALIGN.CENTER),
            (adp_s, C_BLUE if adp_s.startswith("Ya") else C_SLATE, is_usulan, PP_ALIGN.CENTER),
            (role, C_BLUE if is_usulan else C_SLATE, is_usulan, PP_ALIGN.LEFT),
        ]
        for (cx, cw), (vtxt, vc, vb, valign_h) in zip(zip(col_xs, col_ws), vals):
            pad = 0.04 if valign_h == PP_ALIGN.CENTER else 0.12
            add_text(slide, cx + pad, ry + 0.06, cw - 2 * pad, rh - 0.12, vtxt,
                     font=FONT_BODY, size=13.2 if not is_usulan else 13.5, bold=vb, color=vc,
                     align=valign_h, valign=MSO_ANCHOR.MIDDLE)
        ry += rh + rgap

    add_text(
        slide, in2_l, ry + 0.02, in2_w, 0.30,
        "*Skenario E (FO utama + failover Starlink) digunakan sebagai acuan batas kurva E\u2013U, bukan kandidat pembanding.",
        font=FONT_BODY, size=11.8, italic=True, color=C_SLATE
    )

    # 4-Stage Validation Pipeline
    add_text(
        slide, in2_l, 6.86, in2_w, 0.30,
        "Tahapan Validasi Berjenjang (Aliran Probe Identik untuk A\u2013D pada Replay & Shadow Mode)",
        font=FONT_BODY, size=13.4, bold=True, color=C_NAVY
    )
    st_t, st_h = 7.22, 0.94
    st_gap = 0.24
    st_w = (in2_w - 3 * st_gap) / 4.0  # 2.2425
    stages = [
        ("1. Replay Data", "Rekaman identik A\u2013D", C_WHITE, C_BLUE),
        ("2. Shadow Mode", "Real-time paralel", C_WHITE, C_BLUE),
        ("3. Fase Aktif", "Blok berimbang A vs D", C_ORANGE_SOFT, C_ORANGE),
        ("4. Uji Statistik", "Paired t / Wilcoxon / MW-U", C_BLUE_SOFT, C_BLUE),
    ]
    for i, (shd, ssub, sbg, sbrd) in enumerate(stages):
        sl = in2_l + i * (st_w + st_gap)
        add_rect(slide, sl, st_t, st_w, st_h, fill=sbg, line_color=sbrd, line_pt=1.4, adj=0.14)
        add_rich(
            slide, sl + 0.08, st_t + 0.08, st_w - 0.16, st_h - 0.16,
            [
                [(shd, FONT_BODY, 13.4, True, False, C_NAVY)],
                [(ssub, FONT_BODY, 11.8, False, False, C_SLATE)],
            ],
            align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE, space_after=3
        )
        if i < 3:
            add_arrow_tri(slide, sl + st_w + st_gap / 2.0, st_t + st_h / 2.0, w=0.16, h=0.14, direction="right", color=C_ORANGE)

    # Bottom Dual Hypothesis Cards (H1 & H2 — Target Pengujian)
    h_t, h_h = 8.36, 2.10
    h_gap = 0.25
    hw = (in2_w - h_gap) / 2.0  # 4.72

    # H1 Card
    add_rect(slide, in2_l, h_t, hw, h_h, fill=C_BLUE, adj=0.07)
    add_rect(slide, in2_l + 0.06, h_t + 0.16, 0.11, h_h - 0.32, fill=C_ORANGE, rounded=False)
    add_rich(
        slide, in2_l + 0.30, h_t + 0.14, hw - 0.44, h_h - 0.26,
        [
            [("UJI H1 \u00b7 EVALUASI METODE (D vs B & C)", FONT_BODY, 11.8, True, False, C_GOLD_TXT)],
            [("Target: E \u2193  |  F \u2193  |  U setara", FONT_BODY, 16.5, True, False, C_WHITE)],
            [("Membandingkan metode usulan (D) terhadap k-sampel (B) & CUSUM simetris (C) pada aliran probe identik.", FONT_BODY, 12.4, False, False, C_SUB_LIGHT)],
            [("Uji: Uji-t berpasangan / Wilcoxon signed-rank.", FONT_BODY, 11.8, False, True, C_GOLD_TXT)],
        ],
        valign=MSO_ANCHOR.MIDDLE, line_spacing=1.16, space_after=4
    )

    # H2 Card
    h2_l = in2_l + hw + h_gap
    add_rect(slide, h2_l, h_t, hw, h_h, fill=C_BLUE, adj=0.07)
    add_rect(slide, h2_l + 0.06, h_t + 0.16, 0.11, h_h - 0.32, fill=C_ORANGE, rounded=False)
    add_rich(
        slide, h2_l + 0.30, h_t + 0.14, hw - 0.44, h_h - 0.26,
        [
            [("UJI H2 \u00b7 EVALUASI IMPLEMENTASI (D vs A)", FONT_BODY, 11.8, True, False, C_GOLD_TXT)],
            [("Target: E \u2193  |  QoS Klien \u2191", FONT_BODY, 16.5, True, False, C_WHITE)],
            [("Membandingkan sistem usulan (D) terhadap PCC statis 1:1:1 (A) pada delay, jitter, packet loss, & throughput.", FONT_BODY, 12.4, False, False, C_SUB_LIGHT)],
            [("Uji: Paired t / Wilcoxon & Mann\u2013Whitney U (fase aktif).", FONT_BODY, 11.8, False, True, C_GOLD_TXT)],
        ],
        valign=MSO_ANCHOR.MIDDLE, line_spacing=1.16, space_after=4
    )

    slide.notes_slide.notes_text_frame.text = (
        "Slide ini menegaskan dua hal yang sering ditanyakan dewan penguji: di mana letak kontribusi ilmiah penelitian ini, "
        "dan bagaimana rancangan uji bandingnya.\n\n"
        "Di panel kiri, kami memisahkan secara tegas tiga lapisan. Pertama, CUSUM dua arah, histeresis, dan SRLG merupakan landasan teori, "
        "bukan klaim kebaruan. Kedua, kontribusi utama penelitian terletak di lapisan tengah (kotak putus-putus tebal pada Gambar 11), "
        "yaitu pemodelan eksplisit komitmen per-koneksi (NAT/conntrack), penurunan ambang asimetris adaptif (h↓, h↑) secara analitis dari "
        "fungsi objektif dan headroom kapasitas H, serta validasi bertahap yang tidak bergantung pada merek perangkat. Ketiga, PCC MikroTik "
        "hanya berperan sebagai studi kasus aktuator (didampingi pembanding Linux nftables).\n\n"
        "Di panel kanan, matriks uji banding mengikuti Tabel 8 dan Tabel 9 proposal: Skenario D (usulan) diuji terhadap Skenario B (k-sampel) "
        "dan Skenario C (CUSUM simetris) pada aliran probe identik untuk menjawab H1 (target E↓, F↓ pada U setara), serta terhadap Skenario A "
        "(PCC statis 1:1:1) pada blok waktu berimbang untuk menjawab H2 (target E↓ dan peningkatan QoS klien). Seluruh target di bawah masih "
        "berstatus hipotesis yang akan diuji pada tahap eksperimen."
    )


def main():
    if not PPT_PATH.exists():
        raise FileNotFoundError(PPT_PATH)

    SCRATCH_DIR.mkdir(parents=True, exist_ok=True)
    shutil.copy2(PPT_PATH, READ_COPY)
    shutil.copy2(READ_COPY, BACKUP_PATH)
    print(f"Backup saved: {BACKUP_PATH}")

    prs = Presentation(str(READ_COPY))
    blank_layout = prs.slide_layouts[6]

    while len(prs.slides) < 14:
        prs.slides.add_slide(blank_layout)

    build_slide_13(prs.slides[12])
    build_slide_14(prs.slides[13])

    try:
        prs.save(str(PPT_PATH))
        print(f"SUCCESS: Added/updated Slides 13-14 in {PPT_PATH} (total={len(prs.slides)} slides)")
    except PermissionError:
        prs.save(str(FALLBACK_PATH))
        print(f"LOCKED: {PPT_PATH.name} sedang terbuka; disimpan ke {FALLBACK_PATH}")


if __name__ == "__main__":
    main()
