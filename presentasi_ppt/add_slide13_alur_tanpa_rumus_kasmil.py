# -*- coding: utf-8 -*-
"""Add Slide 13 (Integrasi Dua Loop & Posisi Kontribusi Penelitian — tanpa rumus)
to presentasi_ppt/kasmil_papalia_proposal.pptx, reproducing the user's conceptual
two-loop architecture diagram in 100% native editable shapes styled identically
to Slides 1-12 (UNHAS Royal Blue #004AAD + Warm Orange #FBA319 + Garet Bold / Arimo
+ UNHAS emblem), with plain-language explanations and strictly ZERO mathematical formulas.

Slides 1-12 are left 100% untouched. Idempotent if re-run.
"""
import pathlib
import shutil
import sys
from pptx import Presentation
from pptx.enum.dml import MSO_LINE_DASH_STYLE
from pptx.enum.shapes import MSO_SHAPE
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
FALLBACK_PATH = BASE_DIR / "kasmil_papalia_proposal_slide13.pptx"
SCRATCH_DIR = pathlib.Path(
    r"C:\Users\kasmi\.gemini\antigravity\brain\77f85ab4-cd56-4289-b29a-8710bd848853\scratch"
)
READ_COPY = SCRATCH_DIR / "kasmil_read_s13.pptx"
BACKUP_PATH = SCRATCH_DIR / "kasmil_pre_slide13_backup.pptx"


def add_dashed_panel(slide, l, t, w, h, *, fill=C_BLUE_SOFT, line_color=C_BLUE, pt=2.2, adj=0.06):
    sh = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(l), Inches(t), Inches(w), Inches(h))
    sh.adjustments[0] = adj
    sh.fill.solid()
    sh.fill.fore_color.rgb = fill
    sh.line.color.rgb = line_color
    sh.line.width = Pt(pt)
    sh.line.dash_style = MSO_LINE_DASH_STYLE.DASH
    sh.shadow.inherit = False
    return sh


def build_slide_13(slide):
    clear_slide(slide)
    add_unhas_chrome(
        slide,
        "INTEGRASI DUA LOOP & POSISI KONTRIBUSI",
        "Alur kerja terpadu dari pengamatan kualitas jalur dan kondisi operasional hingga eksekusi rasio PCC untuk koneksi baru.",
        tag_label="PENJELASAN KONSEPTUAL  /  ARSITEKTUR KEPUTUSAN"
    )

    # ==================================================================
    # PANEL 01 (Left): Conceptual Two-Loop Flow Diagram (ZERO formulas)
    # ==================================================================
    p1_l, p1_t, p1_w, p1_h = 0.60, 1.90, 10.60, 8.76
    add_panel(slide, p1_l, p1_t, p1_w, p1_h, "01  |  Diagram Alur Dua Loop & Letak Kontribusi")

    in_l = p1_l + 0.30
    in_w = p1_w - 0.60  # 10.00
    col_gap = 0.44
    col_w = (in_w - col_gap) / 2.0  # 4.78
    c1_l = in_l
    c2_l = in_l + col_w + col_gap
    c1_cx = c1_l + col_w / 2.0
    c2_cx = c2_l + col_w / 2.0
    mid_cx = in_l + in_w / 2.0

    # Column Headers (Loop Cepat vs Loop Lambat)
    hdr_t, hdr_h = 2.68, 0.50
    add_rect(slide, c1_l, hdr_t, col_w, hdr_h, fill=C_BLUE, adj=0.22)
    add_rich(
        slide, c1_l + 0.12, hdr_t + 0.04, col_w - 0.24, hdr_h - 0.08,
        [[
            ("Loop Cepat   ", FONT_BODY, 15.0, True, False, C_WHITE),
            ("(\u00b16 detik)", FONT_BODY, 13.0, False, False, C_SUB_LIGHT),
        ]],
        align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE
    )

    add_rect(slide, c2_l, hdr_t, col_w, hdr_h, fill=C_ORANGE, adj=0.22)
    add_rich(
        slide, c2_l + 0.12, hdr_t + 0.04, col_w - 0.24, hdr_h - 0.08,
        [[
            ("Loop Lambat   ", FONT_BODY, 15.0, True, False, C_NAVY),
            ("(2 menit)", FONT_BODY, 13.0, True, False, C_ORANGE_DARK),
        ]],
        align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE
    )

    # 4 Stacked Process Boxes on Each Loop
    fast_steps = [
        ("Packet Loss & RTT", "Hasil uji ping dua target per jalur WAN"),
        ("Klasifikasi pola biner", "Normal, satu target, atau kedua target buruk"),
        ("Pembobotan bukti (LLR)", "Menilai kekuatan bukti tiap siklus pengamatan"),
        ("CUSUM dua arah", "Mengakumulasi bukti degradasi & pemulihan"),
    ]
    slow_steps = [
        ("Data operasional", "Beban trafik, kapasitas, & stok koneksi"),
        ("Estimasi umur koneksi", "Memperkirakan lama sesi tertambat di jalur"),
        ("Perhitungan headroom", "Mengukur sisa kapasitas cadangan jalur sehat"),
        ("Penurunan ambang adaptif", "Menentukan batas evakuasi & pemulihan aktif"),
    ]

    box_t0 = 3.30
    box_h = 0.54
    box_gap = 0.14  # clean room for crisp downward arrow

    for idx in range(4):
        by = box_t0 + idx * (box_h + box_gap)

        # Left column step (Loop Cepat)
        add_rect(slide, c1_l, by, col_w, box_h, fill=C_WHITE, line_color=C_BLUE_LINE, line_pt=1.35, adj=0.14)
        add_rect(slide, c1_l + 0.04, by + 0.09, 0.08, box_h - 0.18, fill=C_BLUE, rounded=False)
        add_rich(
            slide, c1_l + 0.20, by + 0.04, col_w - 0.30, box_h - 0.08,
            [
                [(fast_steps[idx][0], FONT_BODY, 13.5, True, False, C_NAVY)],
                [(fast_steps[idx][1], FONT_BODY, 10.6, False, False, C_SLATE)],
            ],
            align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE, line_spacing=1.08, space_after=1
        )

        # Right column step (Loop Lambat)
        add_rect(slide, c2_l, by, col_w, box_h, fill=C_WHITE, line_color=C_ORANGE_LINE, line_pt=1.35, adj=0.14)
        add_rect(slide, c2_l + 0.04, by + 0.09, 0.08, box_h - 0.18, fill=C_ORANGE, rounded=False)
        add_rich(
            slide, c2_l + 0.20, by + 0.04, col_w - 0.30, box_h - 0.08,
            [
                [(slow_steps[idx][0], FONT_BODY, 13.5, True, False, C_NAVY)],
                [(slow_steps[idx][1], FONT_BODY, 10.6, False, False, C_SLATE)],
            ],
            align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE, line_spacing=1.08, space_after=1
        )

        if idx < 3:
            ay = by + box_h + box_gap / 2.0
            add_arrow_tri(slide, c1_cx, ay, w=0.16, h=0.09, direction="down", color=C_BLUE)
            add_arrow_tri(slide, c2_cx, ay, w=0.16, h=0.09, direction="down", color=C_ORANGE_DARK)

    # Merge Bracket from both loops -> Dashed Novelty Box
    y_bot4 = box_t0 + 3 * (box_h + box_gap) + box_h  # 5.88
    y_br = 6.04
    y_nov = 6.26
    add_line_seg(slide, c1_cx, y_bot4, c1_cx, y_br, color=C_NAVY, pt=2.2)
    add_line_seg(slide, c2_cx, y_bot4, c2_cx, y_br, color=C_NAVY, pt=2.2)
    add_line_seg(slide, c1_cx, y_br, c2_cx, y_br, color=C_NAVY, pt=2.2)
    add_line_seg(slide, mid_cx, y_br, mid_cx, y_nov - 0.05, color=C_BLUE, pt=2.4)
    add_arrow_tri(slide, mid_cx, y_nov - 0.05, w=0.22, h=0.13, direction="down", color=C_BLUE)

    # Middle Highlighted Dashed Box: KONTRIBUSI UTAMA PENELITIAN (ZERO FORMULAS!)
    nov_h = 2.08
    add_dashed_panel(slide, in_l, y_nov, in_w, nov_h, fill=C_BLUE_SOFT, line_color=C_BLUE, pt=2.2, adj=0.06)

    add_badge(slide, in_l + (in_w - 3.10) / 2.0, y_nov + 0.10, 3.10, 0.28, "KONTRIBUSI UTAMA PENELITIAN", fill=C_ORANGE, text_color=C_WHITE, size=10.6)
    add_text(
        slide, in_l + 0.20, y_nov + 0.42, in_w - 0.40, 0.36,
        "Histeresis Asimetris Sekuensial dengan Ambang Adaptif",
        font=FONT_BODY, size=16.5, bold=True, color=C_BLUE, align=PP_ALIGN.CENTER
    )
    add_line_seg(slide, in_l + 0.35, y_nov + 0.82, in_l + in_w - 0.35, y_nov + 0.82, color=C_BLUE_LINE, pt=1.1)

    # Two Decision Model Sub-Cards inside Dashed Box: S↓ ≥ h↓ (Evakuasi) & S↑ ≥ h↑ (Pemulihan)
    sub_t = y_nov + 0.88
    sub_h = 0.80
    sub_gap = 0.26
    sub_w = (in_w - 0.60 - sub_gap) / 2.0  # 4.57
    sub_l1 = in_l + 0.30
    sub_l2 = sub_l1 + sub_w + sub_gap

    def add_math_cond(l, t, w, h, arrow_ch, label_txt, label_col, fill_c, brd_c):
        add_rect(slide, l, t, w, h, fill=fill_c, line_color=brd_c, line_pt=1.4, adj=0.14)
        tb = slide.shapes.add_textbox(Inches(l + 0.12), Inches(t + 0.04), Inches(w - 0.24), Inches(h - 0.08))
        tf = tb.text_frame
        tf.word_wrap = True
        tf.vertical_anchor = MSO_ANCHOR.MIDDLE
        tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = Inches(0)

        # Paragraph 1: S^arrow >= h^arrow (genuine PowerPoint superscript)
        p1 = tf.paragraphs[0]
        p1.alignment = PP_ALIGN.CENTER
        p1.space_after = Pt(2)

        def _add_r(p, txt, *, sz=18.5, bld=True, itl=False, sup=False, col=C_NAVY, fn="Georgia"):
            r = p.add_run()
            r.text = txt
            r.font.name = fn
            r.font.size = Pt(sz)
            r.font.bold = bld
            r.font.italic = itl
            r.font.color.rgb = col
            if sup:
                r._r.get_or_add_rPr().set("baseline", "35000")

        _add_r(p1, "S", sz=19.5, itl=True, fn="Georgia")
        _add_r(p1, "\u2009" + arrow_ch, sz=13.5, sup=True, fn=FONT_BODY)
        _add_r(p1, "  \u2265  ", sz=18.0, bld=True, fn=FONT_BODY)
        _add_r(p1, "h", sz=19.5, itl=True, fn="Georgia")
        _add_r(p1, "\u2009" + arrow_ch, sz=13.5, sup=True, fn=FONT_BODY)

        # Paragraph 2: Evakuasi / Pemulihan
        p2 = tf.add_paragraph()
        p2.alignment = PP_ALIGN.CENTER
        _add_r(p2, label_txt, sz=15.0, bld=True, col=label_col, fn=FONT_BODY)

    add_math_cond(sub_l1, sub_t, sub_w, sub_h, "\u2193", "Evakuasi", C_RED, C_RED_SOFT, C_RED_LINE)
    add_math_cond(sub_l2, sub_t, sub_w, sub_h, "\u2191", "Pemulihan", C_TEAL, C_TEAL_SOFT, C_TEAL_LINE)

    add_text(
        slide, in_l + 0.24, y_nov + 1.74, in_w - 0.48, 0.30,
        "Jika syarat transisi belum terpenuhi, pertahankan status.",
        font=FONT_BODY, size=12.2, italic=True, color=C_NAVY, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE
    )

    # Arrow down from Dashed Novelty Box -> Peta Aksi & Kuantisasi
    y_act = 8.58
    add_line_seg(slide, mid_cx, y_nov + nov_h, mid_cx, y_act - 0.04, color=C_BLUE, pt=2.0)
    add_arrow_tri(slide, mid_cx, y_act - 0.04, w=0.18, h=0.11, direction="down", color=C_BLUE)

    # Lower Box 1: Peta Aksi dan Kuantisasi
    act_h = 0.78
    add_rect(slide, in_l, y_act, in_w, act_h, fill=C_WHITE, line_color=C_BLUE, line_pt=1.5, adj=0.14)
    add_rich(
        slide, in_l + 0.24, y_act + 0.06, in_w - 0.48, act_h - 0.12,
        [
            [("Peta Aksi dan Kuantisasi", FONT_BODY, 15.2, True, False, C_NAVY)],
            [("Menentukan perubahan rasio dengan mempertimbangkan risiko bersama dan perubahan minimal", FONT_BODY, 12.2, False, False, C_SLATE)],
        ],
        align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE, space_after=2
    )

    # Arrow down -> PCC MikroTik
    y_pcc = 9.60
    add_line_seg(slide, mid_cx, y_act + act_h, mid_cx, y_pcc - 0.04, color=C_BLUE, pt=2.0)
    add_arrow_tri(slide, mid_cx, y_pcc - 0.04, w=0.18, h=0.11, direction="down", color=C_BLUE)

    # Lower Box 2: PCC MikroTik (Royal Blue actuator box with orange strip)
    pcc_h = 0.86
    add_rect(slide, in_l, y_pcc, in_w, pcc_h, fill=C_BLUE, adj=0.14)
    add_rect(slide, in_l + 0.06, y_pcc + 0.13, 0.11, pcc_h - 0.26, fill=C_ORANGE, rounded=False)
    add_badge(slide, in_l + in_w - 1.56, y_pcc + 0.26, 1.36, 0.34, "Aktuator", fill=C_ORANGE, text_color=C_WHITE, size=11.5)
    add_rich(
        slide, in_l + 0.32, y_pcc + 0.08, in_w - 2.00, pcc_h - 0.16,
        [
            [("PCC MikroTik", FONT_BODY, 16.0, True, False, C_WHITE)],
            [("Mengeksekusi keputusan perubahan rasio khusus untuk koneksi baru (sesi lama tetap aman)", FONT_BODY, 12.4, False, False, C_SUB_LIGHT)],
        ],
        align=PP_ALIGN.LEFT, valign=MSO_ANCHOR.MIDDLE, space_after=2
    )

    # ==================================================================
    # PANEL 02 (Right): Formula-Free Intuitive Explanation Cards
    # ==================================================================
    p2_l, p2_t, p2_w, p2_h = 11.50, 1.90, 7.55, 8.76
    add_panel(slide, p2_l, p2_t, p2_w, p2_h, "02  |  Penjelasan Cara Kerja (Konseptual)")

    r_l = p2_l + 0.28
    r_w = p2_w - 0.56  # 6.99

    cards = [
        ("1", C_ORANGE, "Pemisahan Dua Skala Waktu",
         "Loop Cepat (\u00b16 detik) fokus mengumpulkan bukti mutu tiap jalur agar responsif tanpa tertipu gangguan sesaat, sedangkan Loop Lambat (2 menit) membaca beban dan cadangan kapasitas untuk mengatur batas keputusan."),
        ("2", C_BLUE, "Asimetris dan Adaptif terhadap Kapasitas",
         "Evakuasi dibuat lebih cepat untuk melindungi koneksi baru dari jalur buruk, sedangkan pemulihan dibuat lebih sabar agar tidak kembali prematur. Saat jam sibuk, batas otomatis melunak agar kapasitas sehat tidak tertahan."),
        ("3", C_ORANGE, "Zona Penyangga Mencegah Flapping",
         "Selama bukti degradasi atau pemulihan belum cukup kuat, status jalur dipertahankan. Cara ini meredam fluktuasi singkat sehingga router tidak berulang kali mengubah aturan."),
        ("4", C_BLUE, "Eksekusi Aman Tanpa Memutus Sesi",
         "Peta aksi mengalihkan beban jalur bermasalah ke jalur yang berbeda risiko, lalu PCC MikroTik menerapkan rasio baru hanya pada koneksi baru sementara koneksi aktif tetap berjalan stabil."),
    ]

    cy = 2.72
    ch = 1.44
    cgap = 0.16
    for num, c_fill, head, desc in cards:
        add_rect(slide, r_l, cy, r_w, ch, fill=C_WHITE, line_color=C_BORDER, line_pt=1.2, adj=0.08)
        add_num_circle(slide, r_l + 0.18, cy + 0.44, 0.54, num, fill=c_fill, size=15.5)
        add_rich(
            slide, r_l + 0.88, cy + 0.10, r_w - 1.04, ch - 0.20,
            [
                [(head, FONT_BODY, 14.8, True, False, C_NAVY)],
                [(desc, FONT_BODY, 12.2, False, False, C_SLATE)],
            ],
            valign=MSO_ANCHOR.MIDDLE, line_spacing=1.15, space_after=3
        )
        cy += ch + cgap

    # Bottom Royal Blue Key Takeaway Box
    bn_t = 9.16
    bn_h = 1.30
    add_rect(slide, r_l, bn_t, r_w, bn_h, fill=C_BLUE, adj=0.09)
    add_rect(slide, r_l + 0.06, bn_t + 0.15, 0.12, bn_h - 0.30, fill=C_ORANGE, rounded=False)
    add_rich(
        slide, r_l + 0.34, bn_t + 0.12, r_w - 0.50, bn_h - 0.24,
        [
            [("RINGKASAN POSISI PENELITIAN", FONT_BODY, 11.8, True, False, C_GOLD_TXT)],
            [("Kebaruan berada pada kotak putus-putus yang mempertemukan bukti kualitas jalur dan kondisi kapasitas — PCC MikroTik hanya pelaksana keputusan.", FONT_BODY, 13.4, True, False, C_WHITE)],
        ],
        valign=MSO_ANCHOR.MIDDLE, line_spacing=1.16, space_after=4
    )

    # Natural, formula-free Speaker Notes
    slide.notes_slide.notes_text_frame.text = (
        "Slide ini merangkum keseluruhan alur kerja sistem secara konseptual tanpa rumus matematis.\n\n"
        "Sistem bekerja melalui dua loop paralel. Di kiri, Loop Cepat berjalan setiap sekitar enam detik untuk mengambil "
        "data packet loss dan RTT, mengelompokkan pola pengamatan, memberi bobot kekuatan bukti, lalu mengakumulasi bukti "
        "degradasi dan pemulihan secara berurutan. Di kanan, Loop Lambat berjalan setiap dua menit untuk membaca beban trafik, "
        "memperkirakan umur koneksi, menghitung sisa kapasitas cadangan atau headroom, dan memperbarui batas keputusan yang aktif.\n\n"
        "Kedua loop bertemu pada kotak putus-putus di tengah, yang menjadi kontribusi utama penelitian ini: Histeresis Asimetris "
        "Sekuensial dengan Ambang Adaptif. Jika bukti degradasi melampaui batas evakuasi, jalur segera dievakuasi untuk melindungi "
        "koneksi baru; sebaliknya jika bukti pulih melampaui batas pemulihan yang lebih ketat, jalur baru dikembalikan. Selama syarat "
        "belum terpenuhi, status dipertahankan sebagai zona penyangga untuk mencegah flapping.\n\n"
        "Terakhir, peta aksi dan kuantisasi menentukan perubahan rasio seminimal mungkin dengan memperhatikan risiko bersama, "
        "lalu PCC MikroTik hanya mengeksekusi rasio tersebut bagi koneksi baru sehingga sesi pelanggan yang sedang berjalan tetap aman."
    )


def main():
    if not PPT_PATH.exists():
        raise FileNotFoundError(PPT_PATH)

    SCRATCH_DIR.mkdir(parents=True, exist_ok=True)
    shutil.copy2(PPT_PATH, READ_COPY)
    shutil.copy2(READ_COPY, BACKUP_PATH)
    print(f"Backup saved: {BACKUP_PATH}")

    prs = Presentation(str(READ_COPY))
    # Idempotent: reuse Slide 13 if already created, else append Blank slide
    if len(prs.slides) >= 13:
        target = prs.slides[12]
    else:
        target = prs.slides.add_slide(prs.slide_layouts[6])

    build_slide_13(target)

    try:
        prs.save(str(PPT_PATH))
        print(f"SUCCESS: Added/updated Slide 13 in {PPT_PATH} (total={len(prs.slides)} slides)")
    except PermissionError:
        prs.save(str(FALLBACK_PATH))
        print(f"LOCKED: {PPT_PATH.name} sedang terbuka di PowerPoint; disimpan ke {FALLBACK_PATH}")


if __name__ == "__main__":
    main()
