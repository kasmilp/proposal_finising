# -*- coding: utf-8 -*-
"""Add Slide 14 (Skenario Pengujian & Evaluasi Sistem) to
presentasi_ppt/kasmil_papalia_proposal.pptx, matching the exact UNHAS Slide 1-13
visual theme (Royal Blue #004AAD + Warm Orange #FBA319 + Garet Bold / Arimo +
double circles top-left + UNHAS logo top-right + subtle corner flourish).

100% faithful to proposal_baru.docx Subbab 2.6-2.7 and Tabel 7, 8, 9.
Slides 1-13 are left completely untouched. Idempotent if re-run.
"""
import pathlib
import shutil
import sys
from pptx import Presentation
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches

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
    C_RED_LINE,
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
    add_panel,
    add_rect,
    add_rich,
    add_text,
    add_unhas_chrome,
    clear_slide,
)

PPT_PATH = BASE_DIR / "kasmil_papalia_proposal.pptx"
FALLBACK_PATH = BASE_DIR / "kasmil_papalia_proposal_slide14.pptx"
SCRATCH_DIR = pathlib.Path(
    r"C:\Users\kasmi\.gemini\antigravity\brain\77f85ab4-cd56-4289-b29a-8710bd848853\scratch"
)
READ_COPY = SCRATCH_DIR / "kasmil_read_s14_test.pptx"
BACKUP_PATH = SCRATCH_DIR / "kasmil_pre_slide14_test_backup.pptx"


def build_slide_14_testing(slide):
    clear_slide(slide)
    add_unhas_chrome(
        slide,
        "SKENARIO PENGUJIAN & EVALUASI SISTEM",
        "Desain kuasi-eksperimental bertahap membandingkan 4 kebijakan keputusan (A\u2013D) pada 3 WAN (1 FO + 2 Starlink) disertai uji terkendali.",
        tag_label="METODOLOGI PENGUJIAN  /  SUBBAB 2.6 \u2013 2.7 & TABEL 7\u20139"
    )

    # ==================================================================
    # PANEL 01 (Left): 4 Scenarios (Tabel 8) + Controlled Tests (Subbab 2.6.3)
    # ==================================================================
    p1_l, p1_t, p1_w, p1_h = 0.60, 1.90, 10.35, 8.76
    add_panel(slide, p1_l, p1_t, p1_w, p1_h, "01  |  Skenario Pengujian (Tabel 8) & Uji Terkendali")

    in_l = p1_l + 0.28
    in_w = p1_w - 0.56  # 9.79

    scenarios = [
        ("Skenario A", "Baseline", C_SLATE, C_PANEL, C_WHITE, C_BORDER, 1.2,
         "PCC Statis Rasio Tetap (1 : 1 : 1)",
         "Konfigurasi eksisting lokasi penelitian; rasio tetap tanpa respons degradasi \u2192 pembanding implementasi (H2).",
         False),
        ("Skenario B", "Heuristik", C_RED, C_RED_SOFT, C_WHITE, C_BORDER, 1.2,
         "Histeresis k-Sampel Berturut (k = 3)",
         "Status berubah setelah k sampel buruk/baik berturut-turut (failover umum) \u2192 pembanding metode (H1).",
         False),
        ("Skenario C", "Sekuensial", C_ORANGE_DARK, C_ORANGE_SOFT, C_WHITE, C_BORDER, 1.2,
         "CUSUM Dua Arah Simetris (h\u2191 = h\u2193)",
         "Akumulasi bukti LLR dengan ambang sama kedua arah & peta aksi sama dengan D \u2192 pembanding metode (H1).",
         False),
        ("Skenario D", "Usulan", C_WHITE, C_BLUE, C_BLUE_SOFT, C_BLUE, 1.9,
         "Histeresis Asimetris Sekuensial + Ambang Adaptif",
         "CUSUM dua arah, ambang berbasis headroom kapasitas, peta aksi SRLG, & kuantisasi minimal \u2192 uji H1 & H2.",
         True),
    ]

    sy = 2.70
    sh = 0.84
    sgap = 0.11
    for code, role, tc, bdg_bg, card_bg, brd_c, brd_pt, title, desc, is_usulan in scenarios:
        bar_c = C_BLUE if is_usulan else (C_ORANGE if code == "Skenario C" else tc)
        add_rect(slide, in_l, sy, in_w, sh, fill=card_bg, line_color=brd_c, line_pt=brd_pt, adj=0.10)
        add_rect(slide, in_l + 0.04, sy + 0.11, 0.09, sh - 0.22, fill=bar_c, rounded=False)
        add_text(
            slide, in_l + 0.22, sy + 0.10, 1.38, 0.30, code,
            font=FONT_BODY, size=13.5, bold=True, color=C_BLUE if is_usulan else C_NAVY
        )
        add_badge(slide, in_l + 0.22, sy + 0.44, 1.24, 0.28, role, fill=bdg_bg, text_color=tc, size=10.6)
        add_rich(
            slide, in_l + 1.66, sy + 0.07, in_w - 1.82, sh - 0.14,
            [
                [(title, FONT_BODY, 14.2, True, False, C_BLUE if is_usulan else C_NAVY)],
                [(desc, FONT_BODY, 11.8, False, False, C_NAVY if is_usulan else C_SLATE)],
            ],
            valign=MSO_ANCHOR.MIDDLE, line_spacing=1.12, space_after=2
        )
        sy += sh + sgap

    add_text(
        slide, in_l, 6.42, in_w, 0.28,
        "*Skenario E (FO utama + failover Starlink) digunakan sebagai acuan batas kurva E\u2013U, bukan kandidat pembanding.",
        font=FONT_BODY, size=11.4, italic=True, color=C_SLATE
    )

    # Controlled Testing Section (Subbab 2.6.3)
    add_text(
        slide, in_l, 6.78, in_w, 0.32,
        "Skenario Pengujian Terkendali Pelengkap (Jendela Sepi \u00b7 Injeksi tc/netem & Pembatas Antrean)",
        font=FONT_BODY, size=13.4, bold=True, color=C_NAVY
    )

    ctrl_items = [
        (0, 0, C_ORANGE, C_ORANGE_SOFT, C_ORANGE_LINE, "1. Transien Periodik 15 Detik",
         "Meniru siklus handover Starlink \u2192 menguji ketahanan terhadap alarm palsu & flapping."),
        (1, 0, C_RED, C_RED_SOFT, C_RED_LINE, "2. Degradasi Lambat (Rain Fade)",
         "Injeksi loss/delay bertahap \u2192 mengukur tunda evakuasi, tunda pemulihan, & paparan E."),
        (0, 1, C_BLUE, C_BLUE_SOFT, C_BLUE_LINE, "3. Degradasi Serentak 2 Starlink",
         "Uji gangguan bersama (SRLG) \u2192 memverifikasi pengalihan beban ke jalur Fiber Optic."),
        (1, 1, C_TEAL, C_TEAL_SOFT, C_TEAL_LINE, "4. Headroom Kapasitas Sempit",
         "Emulasi pembatas kapasitas \u2192 membuktikan asimetri mengecil otomatis saat jam sibuk."),
    ]
    cw = (in_w - 0.22) / 2.0  # 4.785
    ch = 1.14
    cy0 = 7.18
    cgap_y = 0.14
    for col_i, row_i, bar_c, bg_c, ln_c, hd, ds in ctrl_items:
        cl = in_l + col_i * (cw + 0.22)
        ct = cy0 + row_i * (ch + cgap_y)
        add_rect(slide, cl, ct, cw, ch, fill=bg_c, line_color=ln_c, line_pt=1.2, adj=0.10)
        add_rect(slide, cl + 0.04, ct + 0.12, 0.08, ch - 0.24, fill=bar_c, rounded=False)
        add_rich(
            slide, cl + 0.22, ct + 0.08, cw - 0.34, ch - 0.16,
            [
                [(hd, FONT_BODY, 13.4, True, False, C_NAVY)],
                [(ds, FONT_BODY, 11.6, False, False, C_SLATE)],
            ],
            valign=MSO_ANCHOR.MIDDLE, line_spacing=1.14, space_after=2
        )

    # Bottom Cross-Actuator Independence Pill inside Panel 01
    add_rect(slide, in_l, 9.74, in_w, 0.72, fill=C_WHITE, line_color=C_BLUE, line_pt=1.4, adj=0.16)
    add_rich(
        slide, in_l + 0.18, 9.78, in_w - 0.36, 0.64,
        [[
            ("Uji Lintas Aktuator (Agnostik Perangkat): ", FONT_BODY, 12.6, True, False, C_BLUE),
            ("Keempat pola diulang identik pada ", FONT_BODY, 12.6, False, False, C_NAVY),
            ("PCC RouterOS MikroTik", FONT_BODY, 12.6, True, False, C_NAVY),
            (" & ", FONT_BODY, 12.6, False, False, C_NAVY),
            ("Linux nftables (jhash)", FONT_BODY, 12.6, True, False, C_NAVY),
            (" untuk membuktikan independensi merek perangkat.", FONT_BODY, 12.6, False, False, C_NAVY),
        ]],
        align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE, line_spacing=1.14
    )

    # ==================================================================
    # PANEL 02 (Right): Validation Pipeline + Metrics + Hypothesis Testing
    # ==================================================================
    p2_l, p2_t, p2_w, p2_h = 11.25, 1.90, 7.80, 8.76
    add_panel(slide, p2_l, p2_t, p2_w, p2_h, "02  |  Tahapan Validasi, Indikator & Uji Hipotesis")

    r_l = p2_l + 0.28
    r_w = p2_w - 0.56  # 7.24

    # A. 3-Stage Validation Pipeline
    add_text(slide, r_l, 2.70, r_w, 0.30, "Tahapan Pelaksanaan Pengujian (Berjenjang)", font=FONT_BODY, size=13.8, bold=True, color=C_NAVY)

    st_t, st_h = 3.06, 1.18
    st_gap = 0.28
    st_w = (r_w - 2 * st_gap) / 3.0  # 2.226
    stages = [
        ("1. Replay Data", "Rekaman probe identik\nuntuk A\u2013D (berpasangan)", C_WHITE, C_BLUE),
        ("2. Shadow Mode", "Evaluasi real-time paralel\ntanpa ubah router", C_WHITE, C_BLUE),
        ("3. Fase Aktif", "Blok waktu berimbang\nA vs D (sibuk & normal)", C_ORANGE_SOFT, C_ORANGE),
    ]
    for i, (shd, ssub, sbg, sbrd) in enumerate(stages):
        sl = r_l + i * (st_w + st_gap)
        add_rect(slide, sl, st_t, st_w, st_h, fill=sbg, line_color=sbrd, line_pt=1.4, adj=0.12)
        add_rich(
            slide, sl + 0.08, st_t + 0.08, st_w - 0.16, st_h - 0.16,
            [
                [(shd, FONT_BODY, 13.6, True, False, C_NAVY)],
                [(ssub, FONT_BODY, 11.2, False, False, C_SLATE)],
            ],
            align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE, line_spacing=1.15, space_after=3
        )
        if i < 2:
            add_arrow_tri(slide, sl + st_w + st_gap / 2.0, st_t + st_h / 2.0, w=0.18, h=0.14, direction="right", color=C_ORANGE)

    # B. 4 Evaluation Metrics (2x2 grid)
    add_text(slide, r_l, 4.40, r_w, 0.30, "Indikator Evaluasi Utama (Tabel 7)", font=FONT_BODY, size=13.8, bold=True, color=C_NAVY)

    metrics = [
        (0, 0, C_RED, "E", "Paparan Degradasi", "Porsi koneksi baru pada jalur buruk (target: \u2193)."),
        (1, 0, C_ORANGE_DARK, "U", "Kapasitas Tertahan", "Porsi kapasitas sehat tak terpakai (target: setara)."),
        (0, 1, C_BLUE, "F", "Frekuensi Rekonfigurasi", "Perubahan status & pemetaan/jam (target: \u2193)."),
        (1, 1, C_TEAL, "QoS", "Kualitas Sisi Klien", "Delay, jitter, packet loss, throughput (target: \u2191)."),
    ]
    mw = (r_w - 0.20) / 2.0  # 3.52
    mh = 1.06
    my0 = 4.76
    mgap = 0.14
    for col_i, row_i, mcol, sym, mtitle, mdesc in metrics:
        ml = r_l + col_i * (mw + 0.20)
        mt = my0 + row_i * (mh + mgap)
        add_rect(slide, ml, mt, mw, mh, fill=C_WHITE, line_color=C_BORDER, line_pt=1.2, adj=0.10)
        add_badge(slide, ml + 0.14, mt + 0.28, 0.68, 0.48, sym, fill=mcol, text_color=C_WHITE, size=13.5)
        add_rich(
            slide, ml + 0.92, mt + 0.08, mw - 1.04, mh - 0.16,
            [
                [(mtitle, FONT_BODY, 13.0, True, False, C_NAVY)],
                [(mdesc, FONT_BODY, 11.2, False, False, C_SLATE)],
            ],
            valign=MSO_ANCHOR.MIDDLE, line_spacing=1.14, space_after=2
        )

    add_text(
        slide, r_l, 7.08, r_w, 0.30,
        "Stratifikasi variabel penyerta: cuaca (cerah/hujan), jam sibuk/normal, headroom, & laju koneksi baru.",
        font=FONT_BODY, size=11.0, italic=True, color=C_SLATE
    )

    # C. Hypothesis Testing Mapping (Tabel 9, alpha = 0.05)
    add_text(slide, r_l, 7.42, r_w, 0.30, "Pengujian Hipotesis & Uji Statistik (Tabel 9 \u00b7 \u03b1 = 0,05)", font=FONT_BODY, size=13.6, bold=True, color=C_NAVY)

    # H1 Banner
    h1_t, h_h = 7.78, 1.28
    add_rect(slide, r_l, h1_t, r_w, h_h, fill=C_BLUE, adj=0.09)
    add_rect(slide, r_l + 0.06, h1_t + 0.14, 0.11, h_h - 0.28, fill=C_ORANGE, rounded=False)
    add_rich(
        slide, r_l + 0.32, h1_t + 0.10, r_w - 0.48, h_h - 0.20,
        [
            [("UJI H1 \u00b7 EVALUASI METODE (Skenario D vs B & C)", FONT_BODY, 11.8, True, False, C_GOLD_TXT)],
            [("Target: E \u2193 dan F \u2193 pada kapasitas tertahan U setara", FONT_BODY, 14.5, True, False, C_WHITE)],
            [("Uji Shapiro\u2013Wilk \u2192 Uji-t berpasangan / Wilcoxon signed-rank (per jam / episode).", FONT_BODY, 11.8, False, True, C_SUB_LIGHT)],
        ],
        valign=MSO_ANCHOR.MIDDLE, line_spacing=1.15, space_after=3
    )

    # H2 Banner
    h2_t = 9.18
    add_rect(slide, r_l, h2_t, r_w, h_h, fill=C_BLUE, adj=0.09)
    add_rect(slide, r_l + 0.06, h2_t + 0.14, 0.11, h_h - 0.28, fill=C_ORANGE, rounded=False)
    add_rich(
        slide, r_l + 0.32, h2_t + 0.10, r_w - 0.48, h_h - 0.20,
        [
            [("UJI H2 \u00b7 EVALUASI IMPLEMENTASI (Skenario D vs A)", FONT_BODY, 11.8, True, False, C_GOLD_TXT)],
            [("Target: E \u2193 dan QoS Klien \u2191 (delay, jitter, loss, throughput)", FONT_BODY, 14.5, True, False, C_WHITE)],
            [("Uji-t berpasangan / Wilcoxon (replay) & Mann\u2013Whitney U (fase aktif berurutan).", FONT_BODY, 11.8, False, True, C_SUB_LIGHT)],
        ],
        valign=MSO_ANCHOR.MIDDLE, line_spacing=1.15, space_after=3
    )

    # Speaker Notes
    slide.notes_slide.notes_text_frame.text = (
        "Slide ini memaparkan rancangan skenario pengujian dan evaluasi sistem sesuai Subbab 2.6 dan 2.7 proposal.\n\n"
        "Di panel kiri, kami membandingkan empat kebijakan utama (Tabel 8): Skenario A berupa PCC statis 1:1:1 sebagai baseline "
        "eksisting, Skenario B berupa histeresis k-sampel berturut (k=3) yang mewakili failover umum, Skenario C berupa CUSUM "
        "dua arah simetris, dan Skenario D sebagai metode usulan dengan ambang adaptif berbasis headroom serta peta aksi SRLG. "
        "Skenario E (FO utama dengan failover Starlink) hanya dipakai sebagai acuan batas kurva E–U.\n\n"
        "Karena degradasi nyata tidak dapat dipastikan waktu kemunculannya, pengujian lapangan dilengkapi empat uji terkendali "
        "pada jendela sepi menggunakan tc/netem dan pembatas antrean: transien periodik 15 detik, degradasi lambat rain fade, "
        "degradasi serentak dua Starlink, serta headroom sempit — dan seluruhnya diulang identik pada PCC RouterOS serta Linux nftables "
        "untuk membuktikan independensi perangkat.\n\n"
        "Di panel kanan, validasi dijalankan berjenjang mulai dari Replay Data, Shadow Mode serentak, hingga Fase Aktif berimbang A vs D. "
        "Kinerja diukur melalui empat indikator (E, U, F, dan QoS klien) lalu diuji statistik pada taraf α = 0,05 untuk menjawab H1 "
        "(D vs B dan C) serta H2 (D vs A)."
    )


def main():
    if not PPT_PATH.exists():
        raise FileNotFoundError(PPT_PATH)

    SCRATCH_DIR.mkdir(parents=True, exist_ok=True)
    shutil.copy2(PPT_PATH, READ_COPY)
    shutil.copy2(READ_COPY, BACKUP_PATH)
    print(f"Backup saved: {BACKUP_PATH}")

    prs = Presentation(str(READ_COPY))
    # Idempotent: reuse Slide 14 if already added by this script, else append Blank slide
    if len(prs.slides) >= 14:
        target = prs.slides[13]
    else:
        target = prs.slides.add_slide(prs.slide_layouts[6])

    build_slide_14_testing(target)

    try:
        prs.save(str(PPT_PATH))
        print(f"SUCCESS: Added/updated Slide 14 in {PPT_PATH} (total={len(prs.slides)} slides)")
    except PermissionError:
        prs.save(str(FALLBACK_PATH))
        print(f"LOCKED: {PPT_PATH.name} sedang terbuka di PowerPoint; disimpan ke {FALLBACK_PATH}")


if __name__ == "__main__":
    main()
