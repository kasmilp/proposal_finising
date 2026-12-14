"""
Build all 20 Backup Slides (B1-B20), wire all interactive navigation hyperlinks,
verify Main Presentation speaking time (< 5 minutes), and save:
  Presentasi_Sempro_Magister_UNHAS_2026.pptx  (27 slides total)
"""
import os
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from ppt_magister_helpers import (
    BASE_DIR, ASSETS, FONT,
    C_WHITE, C_NAVY, C_NAVY_SOFT, C_BLUE, C_TEAL, C_TEAL_BG, C_RED, C_RED_BG,
    C_INK, C_GRAY, C_MUTED, C_BORDER, C_BG_SOFT, C_BG_GRAY,
    rect, arrow_shape, textbox, bullets, add_picture_fit, set_notes,
    style_cell, cell_borders, add_backup_chrome, build_main_and_menu,
)

OUT_PPTX = os.path.join(BASE_DIR, "Presentasi_Sempro_Magister_UNHAS_2026.pptx")


def make_info_box(slide, x, y, w, h, title, items, col=C_NAVY, bg=C_BG_SOFT,
                  tfs=12.5, bfs=11.0, space_after=4):
    rect(slide, x, y, w, h, fc=bg, ec=col, lw=1.0, rounded=True)
    rect(slide, x, y + 0.05, 0.07, h - 0.10, fc=col)
    textbox(slide, x + 0.14, y + 0.06, w - 0.22, 0.28, title, fs=tfs, bold=True, color=col)
    bullets(slide, x + 0.14, y + 0.35, w - 0.22, h - 0.40, items, fs=bfs, color=C_INK,
            space_after=space_after, line_spacing=1.15)


def make_table(slide, x, y, w, h, headers, rows, col_widths, h_fs=10.5, b_fs=10.0,
               highlight_last=False, center_cols=()):
    t_sh = slide.shapes.add_table(len(rows) + 1, len(headers), Inches(x), Inches(y), Inches(w), Inches(h))
    t = t_sh.table
    for ci, cw in enumerate(col_widths):
        t.columns[ci].width = Inches(cw)
    for ci, htxt in enumerate(headers):
        c = t.cell(0, ci)
        style_cell(c, htxt, fs=h_fs, bold=True, color=C_WHITE, bg=C_NAVY,
                   align=PP_ALIGN.CENTER if ci in center_cols else PP_ALIGN.LEFT)
        cell_borders(c, "0F2D52", "6")
    for ri, row in enumerate(rows, start=1):
        is_last = highlight_last and (ri == len(rows))
        bg = C_TEAL_BG if is_last else (C_WHITE if ri % 2 == 1 else C_BG_SOFT)
        for ci, val in enumerate(row):
            c = t.cell(ri, ci)
            vcol = C_NAVY if (ci == 0 or is_last) else C_INK
            if val == "Ya":
                vcol = C_TEAL
            elif val == "Tidak":
                vcol = C_RED
            style_cell(c, val, fs=b_fs, bold=(ci == 0 or is_last or val in ("Ya", "Tidak")),
                       color=vcol, bg=bg, align=PP_ALIGN.CENTER if ci in center_cols else PP_ALIGN.LEFT)
            cell_borders(c, "0F766E" if is_last else "CBD5E1", "7" if is_last else "5")
    return t


def build_all():
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]

    nav_refs = []  # (shape, target_key)
    main_slides, s_menu, menu_buttons = build_main_and_menu(prs, nav_refs)
    backup_slides = {}

    # ==================================================================
    # B1 (Slide 8): State of the Art & Matriks Penelitian Terdahulu
    # ==================================================================
    sb1 = prs.slides.add_slide(blank)
    backup_slides["B1"] = sb1
    add_backup_chrome(sb1, "B1", "State of the Art dan Matriks Penelitian Terdahulu",
                      "TINJAUAN PUSTAKA", C_NAVY,
                      "Sintesis 19 studi rujukan primer pada Lampiran 1 (Tabel 10) proposal_baru.docx.", nav_refs)

    make_table(
        sb1, 0.50, 0.80, 12.38, 5.15,
        ["Klaster Studi", "Referensi Utama (Tabel 10)", "Metode", "Seki.", "Asim.", "Adaptif H", "Keterbatasan terhadap Masalah Tesis"],
        [
            ["Deteksi Sekuensial", "Page (1954); Lorden (1971); Moustakides (1986); Xie (2021)", "CUSUM optimal ARL–tunda", "Ya", "Tidak", "Tidak", "Kerangka satu arah; ambang ARL tetap, tanpa komitmen per-koneksi."],
            ["CUSUM Jaringan", "Wang et al. (2002); Tartakovsky et al. (2006)", "CUSUM nonparametrik / adaptif", "Ya", "Tidak", "Tidak", "Fokus keamanan/intrusi; bukan alokasi trafik multi-WAN."],
            ["Histeresis Seluler & Cloud", "Stevens-Navarro (2008); Alhabo (2018); Juan (2022); Tournaire (2023)", "Margin beban, TTT, MDP", "Tidak", "Ya", "Parsial", "Domain radio seluler / cloud; belum memuat komitmen NAT multi-WAN."],
            ["Hash, SD-WAN & ML", "Cao (2000); Akella (2008); Troia (2025); Ali et al. (2025)", "Hash statis, SLA timer, ANN", "Tidak", "Tidak", "Tidak", "Timer heuristik atau ANN berat; abaikan osilasi & komitmen koneksi."],
            ["SRLG & Multipath", "Cui et al. (2002); Natarajan et al. (2009)", "Backup SRLG; SCTP PF", "Tidak", "Parsial", "Tidak", "Lapisan transport / rute pasif; tanpa adaptasi headroom."],
            ["PCC MikroTik & LEO", "Amalia (2022); Arfianita (2024); Ma (2023); Hammer (2024); Garcia (2025)", "PCC statis; pengukuran LEO", "Tidak", "Tidak", "Tidak", "Rasio statis atau deskriptif; belum meredam transien 15 dtk."],
            ["USULAN PENELITIAN", "Histeresis Asimetris Sekuensial Adaptif (2026)", "CUSUM 2 arah + fungsi objektif + SRLG", "Ya", "Ya", "Ya", "Menurunkan (h↓, h↑) dari komitmen per-koneksi & headroom; lintas aktuator."],
        ],
        [1.80, 2.55, 2.05, 0.68, 0.72, 0.90, 3.68],
        h_fs=10.0, b_fs=9.3, highlight_last=True, center_cols=(3, 4, 5)
    )
    rect(sb1, 0.50, 6.08, 12.38, 0.86, fc=C_TEAL_BG, ec=C_TEAL, lw=1.1, rounded=True)
    textbox(sb1, 0.68, 6.14, 12.00, 0.74,
            "Kesimpulan Matriks SOTA: Tiap komponen fondasi (CUSUM, histeresis asimetris, SRLG, PCC berbasis hash) telah teruji pada domain masing-masing, tetapi belum ada penelitian yang menyatukannya melalui penurunan analitis ambang asimetris berbasis komitmen per-koneksi dan headroom kapasitas.",
            fs=11.0, bold=True, color=C_NAVY, valign=MSO_ANCHOR.MIDDLE)
    set_notes(sb1, "Matriks ini merangkum 19 studi pada Tabel 10 Lampiran 1 ke dalam enam klaster literatur untuk memperlihatkan secara objektif posisi kebaruan penelitian.")

    # ==================================================================
    # B2 (Slide 9): Karakteristik Degradasi Fiber Optic dan Satelit LEO
    # ==================================================================
    sb2 = prs.slides.add_slide(blank)
    backup_slides["B2"] = sb2
    add_backup_chrome(sb2, "B2", "Karakteristik Degradasi Fiber Optic dan Satelit LEO",
                      "DATA EMPIRIS", C_NAVY,
                      "Sumber: Subbab 1.1 & 1.2.2; Ma (2023); Boeckenholt (2024); Hammer (2024); Garcia (2025); Ullah (2025); Cui (2002).", nav_refs)

    make_info_box(sb2, 0.50, 0.82, 5.95, 3.30, "Jalur Terestrial — Fiber Optic (FO IndiHome)", [
        ("Keunggulan arsitektural: ", "latensi rendah, stabil terhadap cuaca/hujan, dan packet loss sangat kecil pada kondisi normal (q0(00) = 0,99627)."),
        ("Sumber degradasi nyata: ", "oversubscription dan contention ratio pada jam sibuk serta gangguan operasional ISP."),
        ("Bukti studi pendahuluan: ", "pada sesi 17–18 Nov, 57% siklus buruk justru berasal dari FO → asumsi 'FO selalu sehat' tidak benar."),
        ("Batas kapasitas lokal: ", "throughput puncak teramati FO = 82 Mbps, tidak cukup menanggung beban puncak total jaringan (174 Mbps)."),
    ], col=C_NAVY, bg=C_BG_SOFT, tfs=13.5, bfs=11.5, space_after=6)

    make_info_box(sb2, 6.80, 0.82, 6.08, 3.30, "Jalur Satelit LEO — Starlink (2 Terminal: SL-A & SL-B)", [
        ("Sifat stokastik: ", "dinamika throughput & latensi jauh lebih tinggi dari terestrial dengan pemadaman singkat berulang (Ma et al., 2023)."),
        ("Skala lambat (menit) — Rain Fade: ", "curah hujan menjadi prediktor dominan; median downlink turun dari 137 Mbps → 90 Mbps (Ullah et al., 2025)."),
        ("Skala cepat (detik) — Siklus 15 detik: ", "rekonfigurasi penjadwalan & handover satelit memicu lonjakan one-way delay uplink tiap 15 detik (Garcia et al., 2025; Hammer et al., 2024)."),
        ("Dampak pada probe: ", "keduanya termanifestasi langsung sebagai packet loss dan lonjakan RTT di atas median bergulir + 30 ms."),
    ], col=C_RED, bg=C_RED_BG, tfs=13.5, bfs=11.5, space_after=6)

    # Bottom SRLG empirical card
    rect(sb2, 0.50, 4.30, 12.38, 2.58, fc=C_NAVY_SOFT, ec=C_NAVY, lw=1.2, rounded=True)
    textbox(sb2, 0.72, 4.40, 11.95, 0.34, "Temuan Kunci Pra-Penelitian: Shared Risk Link Group (SRLG) antara Starlink A dan Starlink B",
            fs=14.0, bold=True, color=C_NAVY)
    make_table(
        sb2, 0.72, 4.82, 11.95, 1.88,
        ["Temuan Empiris (5 Sesi Awal, ~45 Jam)", "Nilai Terukur", "Implikasi Desain Sistem"],
        [
            ["Peluang bersyarat P(SL-B buruk | SL-A buruk)", "0,57–0,78 (gabungan 0,64)", "Kedua terminal Starlink tidak independen (berbagi atmosfer hujan & konstelasi)."],
            ["Rasio lonjakan terhadap peluang dasar", "≈ 86× peluang dasar (~0,74%)", "Porsi Starlink yang dievakuasi dialihkan ke FO, bukan ke Starlink lainnya (Cui et al., 2002)."],
            ["Beban total WAN vs kapasitas teramati FO", "Rerata 110 / puncak 174 vs 82 Mbps", "Jalur Starlink tidak dapat dimatikan permanen; pemulihan adaptif tetap diperlukan."],
        ],
        [4.15, 2.80, 5.00], h_fs=10.5, b_fs=10.5
    )
    set_notes(sb2, "Slide ini memperlihatkan data literatur dan data lapangan yang mendasari mengapa jalur FO dan dua terminal LEO harus dimodelkan secara heterogen dan sadar risiko bersama SRLG.")

    # ==================================================================
    # B3 (Slide 10): Mekanisme PCC Statis & Penyesuaian Rasio Dinamis
    # ==================================================================
    sb3 = prs.slides.add_slide(blank)
    backup_slides["B3"] = sb3
    add_backup_chrome(sb3, "B3", "Mekanisme PCC Statis dan Penyesuaian Rasio Dinamis",
                      "MEKANISME AKTUATOR", C_NAVY,
                      "Sumber: Subbab 1.2.4, 1.2.5, dan 2.5.5; Cao et al. (2000); Kumar & Golash (2009); Amalia et al. (2022).", nav_refs)

    # Top: Native editable flow of PCC hashing (4 stages)
    textbox(sb3, 0.50, 0.76, 12.38, 0.30, "Alur Kerja Per-Connection Classifier (PCC) pada MikroTik RouterOS", fs=13.5, bold=True, color=C_NAVY)
    pcc_steps = [
        (0.50, "1. Paket Koneksi Baru", "Masuk prerouting dengan\nconnection-mark = no-mark"),
        (3.65, "2. Hash PCC (mod N)", "Atribut src/dst-address\ndipetakan ke bucket 0..N−1"),
        (6.80, "3. Mark Connection", "Diberi connection-mark tetap\n(ISP_FO / ISP_SLA / ISP_SLB)"),
        (9.95, "4. Mark Routing & NAT", "Seluruh paket 1 sesi lewat\ngateway sama (cegah reordering)"),
    ]
    for sx, st, sd in pcc_steps:
        rect(sb3, sx, 1.12, 2.88, 1.18, fc=C_BG_SOFT, ec=C_NAVY, lw=1.1, rounded=True)
        textbox(sb3, sx + 0.10, 1.20, 2.68, 0.30, st, fs=12.0, bold=True, color=C_NAVY, align=PP_ALIGN.CENTER)
        textbox(sb3, sx + 0.10, 1.54, 2.68, 0.68, sd, fs=10.6, color=C_INK, align=PP_ALIGN.CENTER, line_spacing=1.18)
    for ax_x in (3.42, 6.57, 9.72):
        arrow_shape(sb3, ax_x, 1.59, 0.19, 0.22, "right", C_TEAL)

    # Bottom two panels: PCC Statis vs PCC Dinamis (N = 3 fixed, 1 remap)
    rect(sb3, 0.50, 2.52, 5.95, 4.35, fc=C_RED_BG, ec=C_RED, lw=1.2, rounded=True)
    textbox(sb3, 0.70, 2.62, 5.55, 0.34, "PCC Statis (Baseline 1:1:1 — Rasio Tetap)", fs=14.0, bold=True, color=C_RED)
    make_table(
        sb3, 0.70, 3.04, 5.55, 1.85,
        ["Aturan PCC", "Target Mark", "Saat SL-A Degradasi"],
        [
            ["3/0", "ISP_FO", "33,3% → FO (sehat)"],
            ["3/1", "ISP_SLA", "33,3% TETAP → SL-A (buruk!)"],
            ["3/2", "ISP_SLB", "33,3% → SL-B (risiko SRLG)"],
        ],
        [1.10, 1.55, 2.90], h_fs=10.5, b_fs=10.5, center_cols=(0,)
    )
    bullets(sb3, 0.70, 5.05, 5.55, 1.65, [
        "Rasio tidak dievaluasi ulang terhadap packet loss maupun RTT.",
        "Sepertiga koneksi baru terus dikirim ke jalur yang terdegradasi.",
        "Koneksi baru tersebut langsung tertambat NAT hingga selesai.",
    ], fs=11.5, space_after=6)

    rect(sb3, 6.80, 2.52, 6.08, 4.35, fc=C_TEAL_BG, ec=C_TEAL, lw=1.3, rounded=True)
    textbox(sb3, 7.00, 2.62, 5.68, 0.34, "Penyesuaian Rasio Dinamis (Aktuator Metode Usulan)", fs=14.0, bold=True, color=C_TEAL)
    make_table(
        sb3, 7.00, 3.04, 5.68, 1.85,
        ["Aturan PCC", "Target Baru", "Perubahan via API-SSL"],
        [
            ["3/0", "ISP_FO", "Tetap (tidak diubah)"],
            ["3/1", "ISP_FO (pindah!)", "1 perintah set → FO 66,7%"],
            ["3/2", "ISP_SLB", "Tetap (tidak diubah)"],
        ],
        [1.10, 1.68, 2.90], h_fs=10.5, b_fs=10.5, center_cols=(0,)
    )
    bullets(sb3, 7.00, 5.05, 5.68, 1.65, [
        "Divisor N tetap (tidak hapus/tambah rule) → mencegah hash reshuffling.",
        "Hanya berlaku untuk koneksi baru (no-mark); sesi lama di SL-A tuntas alami.",
        "Saat SL-A pulih, 3/1 dikembalikan ke ISP_SLA secara hitless (tanpa putus sesi).",
    ], fs=11.5, space_after=6)
    set_notes(sb3, "Backup slide ini menjelaskan bagaimana PCC memetakan koneksi melalui hash tetap dan bagaimana kontroler cukup memperbarui routing/connection mark pada satu kelompok yang terdampak via API-SSL tanpa mengganggu sesi aktif.")

    # ==================================================================
    # B4 (Slide 11): Komitmen Per-Koneksi dan Konsekuensi NAT
    # ==================================================================
    sb4 = prs.slides.add_slide(blank)
    backup_slides["B4"] = sb4
    add_backup_chrome(sb4, "B4", "Komitmen Per-Koneksi dan Konsekuensi NAT",
                      "LANDASAN MODEL", C_NAVY,
                      "Sumber: Subbab 1.2.9 & 2.5.4; Little (1961); Natarajan et al. (2009).", nav_refs)

    # Top: Why active migration breaks NAT vs graceful drain
    make_info_box(sb4, 0.50, 0.82, 6.00, 2.60, "Mengapa Koneksi Aktif Tidak Dipindahkan Paksa?", [
        ("Tambatan NAT (Connection Tracking): ", "tiap koneksi diikat pada IP publik ISP awal (FO / SL-A / SL-B)."),
        ("Migrasi paksa / connection remove: ", "mengubah IP publik di tengah sesi TCP/UDP → server membalas TCP RST, memutus Zoom, game, VPN, dan transaksi."),
        ("Desain aman (graceful drain): ", "pembaruan rasio hanya mengatur koneksi baru; sesi lama tuntas alami selama umur koneksi L."),
    ], col=C_RED, bg=C_RED_BG, tfs=13.0, bfs=11.3, space_after=6)

    make_info_box(sb4, 6.75, 0.82, 6.13, 2.60, "Estimasi Parameter Komitmen via Hukum Little (Loop Lambat)", [
        ("Laju kedatangan koneksi baru (λ): ", "diukur tiap 120 detik dari penghitung rule mangle connection-state=new per kelompok."),
        ("Stok koneksi aktif (K): ", "diukur tiap 120 detik dari record connection_stock per connection-mark."),
        ("Estimasi rerata umur koneksi: ", "L = K / λ (Little, 1961) → menentukan lama paparan E[min(L, G)] ≈ L·G / (L + G)."),
    ], col=C_NAVY, bg=C_NAVY_SOFT, tfs=13.0, bfs=11.3, space_after=6)

    # Bottom: 2x2 Asymmetric Error Cost Matrix (native table)
    textbox(sb4, 0.50, 3.62, 12.38, 0.30, "Matriks Asimetri Konsekuensi Keputusan pada Pembagian Beban Per-Koneksi",
            fs=13.5, bold=True, color=C_NAVY)
    make_table(
        sb4, 0.50, 3.98, 12.38, 2.90,
        ["Arah Keputusan", "Jenis Kesalahan", "Dampak Fisik pada Jaringan", "Rumusan Biaya pada Fungsi Objektif", "Implikasi Ambang"],
        [
            ["Evakuasi\n(SEHAT → DIEVAKUASI)", "Terlambat evakuasi\n(tunda deteksi)", "λ·w·Δt koneksi baru/siklus tertambat di jalur buruk sepanjang min(L, G)", "C_tunda ∝ λ · w_i · Δt · E[min(L, G)]\n(koneksi-detik)", "Dorong h↓ lebih kecil\n(evakuasi cepat)"],
            ["Evakuasi\n(SEHAT → DIEVAKUASI)", "Evakuasi palsu\n(false alarm)", "Kapasitas jalur sehat c_i menganggur selama durasi τ_fp", "C_salah ∝ β(H) · c_i · τ_fp\n(kapasitas-detik)", "Naikkan h↓ saat\nheadroom H menipis"],
            ["Pemulihan\n(DIEVAKUASI → SEHAT)", "Pemulihan prematur\n(false recovery)", "Koneksi baru tertambat di jalur yg masih buruk selama jendela τ_ev", "C_salah ∝ λ · w_i · τ_ev · E[min(L, G)]\n(koneksi-detik)", "Dorong h↑ lebih besar\n(pulih ekstra hati-hati)"],
            ["Pemulihan\n(DIEVAKUASI → SEHAT)", "Terlambat pulih\n(tunda pemulihan)", "Kapasitas jalur sehat c_i tertahan tiap siklus Δt", "C_tunda ∝ β(H) · c_i · Δt\n(kapasitas-detik)", "Turunkan h↑ saat\nheadroom H menipis"],
        ],
        [2.05, 1.85, 3.35, 3.05, 2.08], h_fs=10.0, b_fs=9.6
    )
    set_notes(sb4, "Matriks ini memperlihatkan mengapa kesalahan pada arah evakuasi dan arah pemulihan memiliki biaya yang berlawanan secara struktural akibat komitmen per-koneksi NAT—yang langsung melahirkan pasangan ambang adaptif Persamaan (8) dan (9).")

    # ==================================================================
    # B5 (Slide 12): Metodologi Penelitian dengan Kerangka NDLC
    # ==================================================================
    sb5 = prs.slides.add_slide(blank)
    backup_slides["B5"] = sb5
    add_backup_chrome(sb5, "B5", "Metodologi Penelitian dengan Kerangka NDLC",
                      "METODOLOGI", C_NAVY,
                      "Sumber: Subbab 2.1–2.3 dan Tabel 1 (Jadwal 3 Bulan) proposal_baru.docx; Amalia et al. (2022).", nav_refs)

    # Top: 6 native NDLC stage boxes connected by arrows
    ndlc = [
        ("1. Analysis", "Bln 1", "Studi literatur &\nrekaman baseline\n≥14 hari (API-SSL)"),
        ("2. Design", "Bln 1", "Model 2-loop,\nCUSUM, ambang,\nJSONL & SRLG"),
        ("3. Simulation", "Bln 1–2", "Replay offline &\ntc/netem (PCC &\nnftables Linux)"),
        ("4. Implementation", "Bln 2", "Shadow mode →\nfase aktif + saklar\nrollback seketika"),
        ("5. Monitoring", "Bln 2–3", "Kuasi-eksperimen\nSkenario A–E:\nE, U, F & QoS"),
        ("6. Management", "Bln 3", "Uji statistik H1/H2,\nstratifikasi &\ndokumentasi"),
    ]
    for i, (st, bln, desc) in enumerate(ndlc):
        x0 = 0.50 + i * 2.09
        col = C_TEAL if i in (2, 3, 4) else C_NAVY
        bg = C_TEAL_BG if i in (2, 3, 4) else C_BG_SOFT
        rect(sb5, x0, 0.84, 1.90, 0.34, fc=col, rounded=True, radius=0.20)
        textbox(sb5, x0, 0.84, 1.90, 0.34, bln, fs=10.5, bold=True, color=C_WHITE, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)
        rect(sb5, x0, 1.24, 1.90, 1.72, fc=bg, ec=col, lw=1.1, rounded=True)
        textbox(sb5, x0 + 0.06, 1.32, 1.78, 0.34, st, fs=11.5, bold=True, color=C_NAVY, align=PP_ALIGN.CENTER)
        textbox(sb5, x0 + 0.08, 1.70, 1.74, 1.18, desc, fs=10.0, color=C_INK, align=PP_ALIGN.CENTER, line_spacing=1.18)
        if i < 5:
            arrow_shape(sb5, x0 + 1.92, 1.98, 0.14, 0.20, "right", C_GRAY)

    # Bottom: Tabel 1 Schedule + Jenis Penelitian card
    make_table(
        sb5, 0.50, 3.22, 7.70, 3.60,
        ["No", "Tahapan NDLC (Tabel 1)", "Bln 1", "Bln 2", "Bln 3"],
        [
            ["1", "Studi literatur, analisis kebutuhan & rekaman baseline (Analysis)", "✓", "", ""],
            ["2", "Perumusan model sistem, uji CUSUM & ambang adaptif (Design)", "✓", "", ""],
            ["3", "Replay offline & mode bayangan (Simulation Prototyping)", "✓", "✓", ""],
            ["4", "Mode bayangan lalu aktif pada jaringan RT/RW Net (Implementation)", "", "✓", ""],
            ["5", "Pengujian & pengumpulan data E, U, F, dan QoS (Monitoring)", "", "✓", "✓"],
            ["6", "Analisis data, evaluasi hipotesis, penyusunan laporan (Management)", "", "", "✓"],
        ],
        [0.50, 5.10, 0.70, 0.70, 0.70], h_fs=10.5, b_fs=10.2, center_cols=(0, 2, 3, 4)
    )
    make_info_box(sb5, 8.42, 3.22, 4.46, 3.60, "Pendekatan & Lokasi Penelitian", [
        ("Jenis: ", "Research & Development (R&D) + desain kuasi-eksperimental."),
        ("Lokasi: ", "RT/RW Net komersial Desa Waeura, Kec. Waplau, Kab. Buru, Maluku (±1 tahun operasi)."),
        ("Alasan kuasi-eksperimen: ", "cuaca, pola pemakaian pelanggan, dan beban aktual riil berada di luar kendali penuh peneliti."),
        ("Keamanan produksi: ", "akun read-only pada shadow mode, lalu akun terbatas mangle + instant rollback pada fase aktif."),
    ], col=C_NAVY, bg=C_BG_SOFT, tfs=12.5, bfs=11.0, space_after=6)
    set_notes(sb5, "Metodologi mengikuti enam tahap NDLC selama tiga bulan sesuai Tabel 1 proposal, dengan penerapan berjenjang yang aman bagi pelanggan produksi.")

    # ==================================================================
    # B6 (Slide 13): Topologi Jaringan Penelitian
    # ==================================================================
    sb6 = prs.slides.add_slide(blank)
    backup_slides["B6"] = sb6
    add_backup_chrome(sb6, "B6", "Topologi Jaringan Penelitian dan Perangkat Keras",
                      "TOPOLOGI RIIL", C_NAVY,
                      "Sumber: Subbab 2.2, 2.4.1, 2.5.1, dan Tabel 2 (Spesifikasi Perangkat Keras).", nav_refs)

    # Left: Native editable topology diagram
    rect(sb6, 0.50, 0.80, 6.75, 6.08, fc=C_BG_SOFT, ec=C_BORDER, lw=1.0, rounded=True)
    textbox(sb6, 0.70, 0.90, 6.35, 0.30, "Topologi Produksi & Segmen Uji (RT/RW Net Desa Waeura)", fs=12.5, bold=True, color=C_NAVY)

    # SRLG dashed indicator cleanly ABOVE WAN 2 & WAN 3 (zero arrow overlap!)
    rect(sb6, 2.88, 1.24, 4.10, 0.28, fc=C_RED_BG, ec=C_RED, lw=0.9, rounded=True, dashed=True)
    textbox(sb6, 2.88, 1.24, 4.10, 0.28, "SRLG: Risiko Hujan & Satelit Bersama (0,64 / 86×)", fs=8.5, bold=True, color=C_RED,
            align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)

    # 3 WANs top
    wans = [
        (0.75, "WAN 1 · Fiber Optic\nModem ZTE / OLT\n(ether3-ISP-C)", C_TEAL, C_TEAL_BG),
        (2.88, "WAN 2 · Starlink A\nGen 4 Residensial\n(ether1-ISP-A)", C_NAVY, C_NAVY_SOFT),
        (5.00, "WAN 3 · Starlink B\nGen 4 Residensial\n(ether2-ISP-B)", C_NAVY, C_NAVY_SOFT),
    ]
    for wx, wt, col, bg in wans:
        rect(sb6, wx, 1.58, 1.98, 0.96, fc=bg, ec=col, lw=1.2, rounded=True)
        textbox(sb6, wx + 0.06, 1.62, 1.86, 0.88, wt, fs=9.4, bold=True, color=C_NAVY, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)

    # Clean vertical arrows all entering Router MikroTik (wide router box spans x=0.75..4.68? Wait: keep WAN3 cleanly routed into Router!)
    # Place Router centered spanning x=0.75..6.98? Even cleaner: Router left-center (0.75..4.55) receives WAN1, WAN2, and WAN3 via clean horizontal bus!
    # Cleanest native diagram: Horizontal WAN bus line at y=2.72 joining WAN1, WAN2, WAN3 -> single thick arrow down into Router!
    rect(sb6, 1.72, 2.54, 0.04, 0.20, fc=C_TEAL)
    rect(sb6, 3.85, 2.54, 0.04, 0.20, fc=C_NAVY)
    rect(sb6, 5.97, 2.54, 0.04, 0.20, fc=C_NAVY)
    rect(sb6, 1.72, 2.72, 4.29, 0.04, fc=C_NAVY)
    arrow_shape(sb6, 2.66, 2.76, 0.22, 0.24, "down", C_NAVY)

    # Router MikroTik center-left
    rect(sb6, 0.75, 3.04, 3.70, 1.18, fc=C_NAVY, rounded=True)
    textbox(sb6, 0.85, 3.10, 3.50, 1.06,
            "Router MikroTik RB1100AHx4\n(ARM · RouterOS 7.22.2)\nAktuator PCC · NAT · /ping WAN",
            fs=10.4, bold=True, color=C_WHITE, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE, line_spacing=1.20)

    # External Server Controller on right of router
    arrow_shape(sb6, 4.50, 3.51, 0.30, 0.24, "right", C_TEAL)
    rect(sb6, 4.84, 3.04, 2.16, 1.18, fc=C_TEAL_BG, ec=C_TEAL, lw=1.4, rounded=True, dashed=True)
    textbox(sb6, 4.90, 3.08, 2.04, 1.10,
            "Server Controller\nMini-PC / RPi (4-core)\nAPI-SSL · Python\nnftables & tc/netem",
            fs=9.4, bold=True, color=C_NAVY, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE, line_spacing=1.16)

    # Downstream switches
    arrow_shape(sb6, 1.95, 4.28, 0.20, 0.32, "down", C_NAVY)
    arrow_shape(sb6, 3.55, 4.28, 0.20, 0.32, "down", C_TEAL)

    rect(sb6, 0.75, 4.62, 2.85, 0.92, fc=C_WHITE, ec=C_NAVY, lw=1.1, rounded=True)
    textbox(sb6, 0.82, 4.66, 2.71, 0.84, "Switch Client (24-port)\nDistribusi LAN Pelanggan\n(RT/RW Net Produksi)",
            fs=9.8, bold=True, color=C_NAVY, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)

    rect(sb6, 3.85, 4.62, 3.15, 0.92, fc=C_WHITE, ec=C_TEAL, lw=1.1, rounded=True)
    textbox(sb6, 3.92, 4.66, 3.01, 0.84, "Switch Uji (5–8p Gigabit)\nLaptop Pengujian (Core Ultra 5)\nWireshark · ping · iperf3 · speedtest",
            fs=9.5, bold=True, color=C_TEAL, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)

    textbox(sb6, 0.72, 5.74, 6.30, 1.00,
            "Catatan Arsitektur: Kontroler berada di port manajemen (di luar data plane produksi) dan tidak membaca telemetri internal Starlink. Segmen uji terpisah menjamin pengukuran QoS klien tanpa mengganggu pelanggan.",
            fs=9.8, italic=True, color=C_GRAY, line_spacing=1.22)

    # Right: Table 2 summary
    make_table(
        sb6, 7.45, 0.80, 5.43, 6.08,
        ["Perangkat (Tabel 2)", "Spesifikasi / Model", "Fungsi Utama"],
        [
            ["Router MikroTik", "RB1100AHx4, ARM", "Router produksi; eksekutor PCC via API-SSL"],
            ["Modem/ONT FO", "Modem ZTE / OLT; 4 LAN", "Terminasi WAN1 (ether3-ISP-C)"],
            ["Terminal Starlink A", "Gen 4 Residensial; 2 LAN", "Terminasi WAN2 (ether1-ISP-A)"],
            ["Terminal Starlink B", "Gen 4 Residensial; 2 LAN", "Terminasi WAN3 (ether2-ISP-B)"],
            ["Server Controller", "Mini-PC / RPi (≥4c, 4GB)", "Kolektor probe, CUSUM, ambang, SRLG"],
            ["Switch Client", "24-port switch", "Distribusi LAN ke pelanggan"],
            ["Switch Uji", "Unmanaged Gigabit 5–8p", "Segmen LAN uji klien QoS"],
            ["Laptop Pengujian", "Acer Aspire Go 14 (Ultra 5)", "Klien pengukuran QoS (iperf3/ping)"],
        ],
        [1.52, 1.78, 2.13], h_fs=9.8, b_fs=9.2
    )
    set_notes(sb6, "Topologi fisik dan seluruh perangkat keras pada Tabel 2 proposal, menegaskan penempatan kontroler di luar data plane router.")

    # ==================================================================
    # B7 (Slide 14): Arsitektur Sistem Kontroler Eksternal
    # ==================================================================
    sb7 = prs.slides.add_slide(blank)
    backup_slides["B7"] = sb7
    add_backup_chrome(sb7, "B7", "Arsitektur Sistem Kontroler Eksternal dan Skema Data",
                      "ARSITEKTUR", C_NAVY,
                      "Sumber: Subbab 2.4.2, 2.5.1–2.5.2, Tabel 3 (Perangkat Lunak), dan Tabel 4 (Rancangan Skema JSONL).", nav_refs)

    # Top: 3-Layer Editable Architecture (Control Plane -> Data Store -> Actuators)
    layers = [
        (0.50, 4.05, "Kontroler Eksternal (Ubuntu 22.04 · Python)", C_NAVY, C_NAVY_SOFT, [
            ("Modul Kolektor: ", "pemicu /ping per WAN via librouteros ≥ 3.2 (API-SSL; REST API tidak dipakai)."),
            ("Loop Cepat (±6 dtk): ", "klasifikasi pola, LLR, CUSUM 2 arah, perbandingan ambang, SRLG, kuantisasi."),
            ("Loop Lambat (2 mnt): ", "baca beban, stok K & λ, Hukum Little, hitung headroom H & ambang adaptif."),
        ]),
        (4.73, 3.92, "Basis Data Deret Waktu (Berkas JSONL)", C_TEAL, C_TEAL_BG, [
            ("record probe: ", "timestamp, siklus_k, link_id, rtt_ms, success, bad."),
            ("record cusum_state: ", "pola_y, llr, S_down, S_up, h_down, h_up, status."),
            ("record connection_stock: ", "total, by_mark (tiap 120 s), laju_baru λ."),
            ("record decision_log: ", "pemicu, bucket_map lama/baru, audit F."),
        ]),
        (8.83, 4.05, "Lapisan Aktuator (Netral-Vendor)", C_BLUE, C_BG_SOFT, [
            ("Aktuator Utama: ", "PCC RouterOS 7.22.2 (ubah mark pada mangle 3/0..3/2 via API-SSL)."),
            ("Aktuator Pembanding: ", "Linux nftables (numgen/jhash) pada host kontroler untuk uji portabilitas."),
            ("Emulasi & Ukur: ", "tc/netem (injeksi loss/delay) + Wireshark, ping, iperf3, speedtest-cli."),
        ]),
    ]
    for lx, lw, lt, col, bg, its in layers:
        make_info_box(sb7, lx, 0.82, lw, 3.05, lt, its, col=col, bg=bg, tfs=11.8, bfs=10.3, space_after=5)
    arrow_shape(sb7, 4.56, 2.22, 0.15, 0.24, "right", C_NAVY)
    arrow_shape(sb7, 8.66, 2.22, 0.15, 0.24, "right", C_TEAL)

    # Bottom: Tabel 4 compact schema table
    textbox(sb7, 0.50, 4.02, 12.38, 0.28, "Ringkasan Skema Metrik Inti pada Basis Data JSONL (Tabel 4)", fs=12.5, bold=True, color=C_NAVY)
    make_table(
        sb7, 0.50, 4.34, 12.38, 2.54,
        ["Kolom Utama", "Tipe Data", "Fungsi dalam Sistem Dua Loop"],
        [
            ["timestamp, siklus_k, link_id", "DATETIME, INT, VARCHAR", "Penanda waktu berurutan & identitas jalur (FO / SL-A / SL-B + grup SRLG)"],
            ["rtt_ms, success, bad, pola_y, llr", "FLOAT, BOOL, CHAR(2), FLOAT", "Hasil /ping per target; bad=1 bila hilang atau RTT > med(W)+30 ms; masukan CUSUM"],
            ["S_down, S_up, h_down, h_up, status", "FLOAT, ENUM", "Statistik CUSUM 2 arah, ambang aktif, dan status SEHAT / DIEVAKUASI"],
            ["bucket_map; total, by_mark, laju_baru", "VARCHAR; INT, JSON, FLOAT", "Audit frekuensi rekonfigurasi F serta masukan estimasi L = K/λ & headroom (tiap 120 s)"],
        ],
        [3.50, 2.50, 6.38], h_fs=10.0, b_fs=9.8
    )
    set_notes(sb7, "Arsitektur memisahkan kontroler berbasis Python dari data plane router melalui API-SSL (pola offloading controller, Ali et al. 2025) sehingga ringan bagi router dan portabel ke nftables Linux.")

    # ==================================================================
    # B8 (Slide 15): Flowchart Sistem Dua Loop (User's Exact B&W Flowchart!)
    # ==================================================================
    sb8 = prs.slides.add_slide(blank)
    backup_slides["B8"] = sb8
    add_backup_chrome(sb8, "B8", "Flowchart Sistem: Loop Cepat (±6 dtk) & Loop Lambat (2 mnt)",
                      "ALUR SISTEM", C_NAVY,
                      "Sumber: Subbab 2.5.6 & Gambar 11 proposal_baru.docx. Kotak garis putus-putus tebal menandai inti kontribusi penelitian.", nav_refs)

    # Left: Exact black-and-white scientific flowchart uploaded by user (no label on dashed box!)
    fc_path = os.path.join(ASSETS, "flowchart_b8_dua_loop.png")
    rect(sb8, 0.50, 0.76, 7.65, 6.20, fc=C_WHITE, ec=C_BORDER, lw=0.8)
    add_picture_fit(sb8, fc_path, 0.56, 0.80, 7.53, 6.12)

    # Right: Structured reading guide (3 clean cards)
    make_info_box(sb8, 8.35, 0.78, 4.53, 1.92, "1. Loop Cepat (±6 detik) — Kiri", [
        ("Observasi: ", "/ping 2 target pada FO, SL-A, SL-B → JSONL → pola 00/01/10/11 → LLR → CUSUM 2 arah."),
        ("Eksekusi berbasis kejadian: ", "Reset CUSUM, Peta Aksi SRLG, & kuantisasi minimal hanya saat status berubah; API-SSL dipanggil hanya jika pemetaan hash berubah."),
    ], col=C_NAVY, bg=C_BG_SOFT, tfs=12.0, bfs=10.3, space_after=4)

    make_info_box(sb8, 8.35, 2.84, 4.53, 1.82, "2. Loop Lambat (2 menit) — Kanan", [
        ("Masukan operasional: ", "beban trafik, kapasitas, stok koneksi K, dan laju koneksi baru λ."),
        ("Adaptasi ambang: ", "estimasi umur koneksi (Hukum Little), hitung headroom, perbarui (h↓, h↑) dari fungsi objektif, lalu kirim ke Loop Cepat."),
    ], col=C_NAVY, bg=C_BG_SOFT, tfs=12.0, bfs=10.3, space_after=4)

    make_info_box(sb8, 8.35, 4.80, 4.53, 2.12, "3. Area Garis Putus-Putus Tebal (Inti Novelty)", [
        ("Kopling lintas loop: ", "melingkupi perhitungan headroom, penentuan ambang adaptif, pembandingan bukti CUSUM, dan keputusan perubahan status."),
        ("Aktuator PCC di luar kotak: ", "PCC MikroTik adalah aktuator implementasi; pembaruan hanya memengaruhi koneksi baru (tambatan NAT)."),
    ], col=C_TEAL, bg=C_TEAL_BG, tfs=12.0, bfs=10.3, space_after=4)
    set_notes(sb8, "Flowchart ilmiah standar dua kalang paralel sesuai Gambar 11 proposal. Area garis putus-putus tebal melintasi kedua loop tanpa label pada garis kotaknya, menandai letak integrasi histeresis asimetris sekuensial dengan ambang adaptif sebagai kebaruan utama.")

    # ==================================================================
    # B9 (Slide 16): Pers. (1) — Klasifikasi Pengamatan Packet Loss & RTT
    # ==================================================================
    sb9 = prs.slides.add_slide(blank)
    backup_slides["B9"] = sb9
    add_backup_chrome(sb9, "B9", "Persamaan (1): Klasifikasi Pengamatan Packet Loss dan RTT",
                      "ILUSTRASI NUMERIK", C_NAVY,
                      "Sumber: Subbab 2.5.3 Persamaan (1) proposal_baru.docx.", nav_refs)

    # Equation banner
    rect(sb9, 0.50, 0.76, 12.38, 0.90, fc=C_BG_SOFT, ec=C_NAVY, lw=1.1, rounded=True)
    add_picture_fit(sb9, os.path.join(ASSETS, "eq_01.png"), 0.70, 0.80, 11.98, 0.82)

    # Left column: Simbol + Tujuan + Hubungan dgn Metode Usulan
    make_info_box(sb9, 0.50, 1.80, 6.05, 2.40, "Penjelasan Simbol & Tujuan Persamaan", [
        ("b_{k,g} ∈ {0, 1}: ", "status sampel buruk (1) atau normal (0) pada siklus k untuk target g ∈ {1, 2} (1.1.1.1 & 8.8.8.8)."),
        ("hilang_{k,g}: ", "indikator kegagalan / packet loss probe /ping satu paket."),
        ("med_W(RTT_g): ", "median bergulir RTT target g selama jendela W = 900 detik (≈150 siklus) agar tahan pencilan."),
        ("Tujuan: ", "mengubah metrik kontinu (loss & RTT) menjadi pola biner y_k = (b_{k,1}, b_{k,2}) ∈ {00, 10, 01, 11}."),
    ], col=C_NAVY, bg=C_BG_SOFT, tfs=12.0, bfs=10.5, space_after=4)

    make_info_box(sb9, 0.50, 4.34, 6.05, 2.56, "Contoh Numerik Ilustratif & Hubungan dengan Metode Usulan", [
        ("Contoh (Starlink A, med_W = 58 ms → batas = 88 ms): ",
         "Siklus A: RTT = (59, 60) ms → pola 00 (normal). Siklus B: RTT = (94, 60) ms → pola 10 (gangguan sisi 1 target saja). Siklus C: RTT = (108, 102) ms atau keduanya hilang → pola 11 (indikasi degradasi jalur)."),
        ("Hubungan ke metode usulan: ", "memisahkan gangguan sisi target (10/01) dari gangguan jalur WAN (11) sebelum masuk perhitungan LLR dan CUSUM dua arah."),
    ], col=C_TEAL, bg=C_TEAL_BG, tfs=12.0, bfs=10.6, space_after=6)

    # Right column: Visualization chart
    rect(sb9, 6.75, 1.80, 6.13, 5.10, fc=C_WHITE, ec=C_BORDER, lw=1.0, rounded=True)
    add_picture_fit(sb9, os.path.join(ASSETS, "chart_b9_rtt.png"), 6.85, 1.92, 5.93, 3.65)
    make_table(
        sb9, 6.92, 5.64, 5.80, 1.12,
        ["Pola y_k", "Arti Fisik", "Perlakuan pada Model"],
        [
            ["00 / 10 / 01", "Normal atau hanya 1 target terganggu", "Memberi bukti normal (ℓ < 0)"],
            ["11", "Kedua target (1.1.1.1 & 8.8.8.8) buruk", "Memberi bukti degradasi jalur (ℓ > 0)"],
        ],
        [1.15, 2.50, 2.15], h_fs=9.5, b_fs=9.2, center_cols=(0,)
    )
    set_notes(sb9, "Persamaan (1) mengubah hasil ping dua target publik menjadi empat pola pengamatan menggunakan median bergulir 900 detik dan ambang +30 ms agar lonjakan relatif terhadap baseline tiap jalur terdeteksi bersih.")

    # ==================================================================
    # B10 (Slide 17): Pers. (2) — Model Distribusi Probabilitas q0 & q1
    # ==================================================================
    sb10 = prs.slides.add_slide(blank)
    backup_slides["B10"] = sb10
    add_backup_chrome(sb10, "B10", "Persamaan (2): Model Distribusi Normal (q0) dan Terdegradasi (q1)",
                      "DATA EMPIRIS", C_NAVY,
                      "Sumber: Subbab 2.5.3 Persamaan (2) dan Tabel 5 (kalibrasi 19 sesi / ~106 jam, 13 Nov–3 Des 2026).", nav_refs)

    rect(sb10, 0.50, 0.76, 12.38, 0.88, fc=C_BG_SOFT, ec=C_NAVY, lw=1.1, rounded=True)
    add_picture_fit(sb10, os.path.join(ASSETS, "eq_02.png"), 0.70, 0.80, 11.98, 0.80)

    # Left: Simbol + Tujuan + Example + Relation
    make_info_box(sb10, 0.50, 1.78, 5.85, 2.40, "Simbol, Tujuan & Hubungan dengan Metode Usulan", [
        ("q_0(y): ", "distribusi empiris 4 pola pada kondisi normal (dikalibrasi dari data bersih + penghalusan Laplace, Tabel 5)."),
        ("q_1(y): ", "model distribusi saat jalur terdegradasi; p_1 = 0,25 adalah tambahan peluang kedua target buruk bersamaan."),
        ("Tujuan: ", "memodelkan hipotesis degradasi tanpa data berlabel besar (berbeda dari ML/ANN) sekaligus melokalisasi gangguan pada pola 11."),
        ("Hubungan ke usulan: ", "rasio q_1(y)/q_0(y) langsung menjadi masukan Persamaan (3) untuk menghitung LLR tiap siklus."),
    ], col=C_NAVY, bg=C_BG_SOFT, tfs=11.8, bfs=10.3, space_after=4)

    # Empirical Table 5
    textbox(sb10, 0.50, 4.28, 5.85, 0.26, "Kalibrasi Empiris q_0 pada 19 Sesi (~106 Jam) — Tabel 5", fs=11.0, bold=True, color=C_NAVY)
    make_table(
        sb10, 0.50, 4.56, 5.85, 1.48,
        ["Jalur", "q0(00)", "q0(10)", "q0(01)", "q0(11)"],
        [
            ["Starlink A", "0,98557", "0,00384", "0,00386", "0,00674"],
            ["Starlink B", "0,98645", "0,00391", "0,00359", "0,00606"],
            ["Fiber Optic", "0,99627", "0,00263", "0,00105", "0,00005"],
        ],
        [1.45, 1.10, 1.10, 1.10, 1.10], h_fs=9.8, b_fs=9.6, center_cols=(1, 2, 3, 4)
    )
    rect(sb10, 0.50, 6.14, 5.85, 0.78, fc=C_TEAL_BG, ec=C_TEAL, lw=1.0, rounded=True)
    textbox(sb10, 0.64, 6.18, 5.58, 0.70,
            "Contoh Hitung Starlink A (p1 = 0,25):  q1(11) = 0,25 + 0,75 × 0,00674 = 0,25506 (melonjak ≈37,8× dari q0(11));  q1(00) = 0,75 × 0,98557 = 0,73918.",
            fs=10.0, bold=True, color=C_NAVY, valign=MSO_ANCHOR.MIDDLE)

    # Right: Distribution chart
    rect(sb10, 6.55, 1.78, 6.33, 5.14, fc=C_WHITE, ec=C_BORDER, lw=1.0, rounded=True)
    add_picture_fit(sb10, os.path.join(ASSETS, "chart_b10_dist.png"), 6.62, 1.96, 6.18, 3.85)
    textbox(sb10, 6.72, 5.90, 5.98, 0.92,
            "Interpretasi: Pada jalur FO yang sangat bersih (q0(11) = 0,00005), kemunculan pola 11 jauh lebih 'mengejutkan' dibanding pada Starlink (0,00674), sehingga bukti degradasi FO melesat jauh lebih cepat.",
            fs=10.2, color=C_GRAY, line_spacing=1.20)
    set_notes(sb10, "Persamaan (2) memodelkan distribusi kondisi terdegradasi sebagai campuran model terhadap kalibrasi empiris q0 dari Tabel 5, dengan parameter awal p1 = 0,25.")

    # ==================================================================
    # B11 (Slide 18): Pers. (3) — Log-Likelihood Ratio (LLR) & Contoh
    # ==================================================================
    sb11 = prs.slides.add_slide(blank)
    backup_slides["B11"] = sb11
    add_backup_chrome(sb11, "B11", "Persamaan (3): Log-Likelihood Ratio (LLR) dan Contoh Perhitungan",
                      "DATA EMPIRIS", C_NAVY,
                      "Sumber: Subbab 2.5.3 Persamaan (3) dan Tabel 6 (dihitung langsung dari q0 Tabel 5 dengan p1 = 0,25).", nav_refs)

    rect(sb11, 0.50, 0.76, 12.38, 0.94, fc=C_BG_SOFT, ec=C_NAVY, lw=1.1, rounded=True)
    add_picture_fit(sb11, os.path.join(ASSETS, "eq_03.png"), 0.65, 0.80, 12.08, 0.86)

    # Left: Symbols, Purpose, Step-by-step calculation
    make_info_box(sb11, 0.50, 1.84, 6.25, 2.05, "Simbol, Tujuan & Hubungan dengan Metode Usulan", [
        ("ℓ(y): ", "skor bukti log-likelihood ratio (satuan nat) pada satu siklus pengamatan."),
        ("Tujuan: ", "mengukur seberapa kuat satu pola mendukung hipotesis degradasi (ℓ > 0) vs normal (ℓ < 0) dengan hanya 2 nilai tetap per jalur → komputasi Loop Cepat sangat ringan."),
        ("Hubungan: ", "nilai ℓ(y_k) langsung dijumlahkan pada CUSUM dua arah Persamaan (4)."),
    ], col=C_NAVY, bg=C_BG_SOFT, tfs=11.8, bfs=10.4, space_after=4)

    make_info_box(sb11, 0.50, 4.02, 6.25, 2.88, "Contoh Perhitungan Langkah demi Langkah (Data Tabel 5 → Tabel 6)", [
        ("Starlink A — Pola 11: ", "ℓ(11) = ln(0,75 + 0,25 / 0,00674) = ln(37,842) = +3,63 nat."),
        ("Fiber Optic — Pola 11: ", "ℓ(11) = ln(0,75 + 0,25 / 0,00005) = ln(5000,75) = +8,48 nat (bukti sangat kuat!)."),
        ("Semua jalur — Pola ≠ 11 (00/10/01): ", "ℓ(lainnya) = ln(1 − 0,25) = ln(0,75) = −0,288 nat."),
        ("Makna penting: ", "1 siklus pola 11 pada Starlink A (+3,63) setara bobotnya dengan ≈12,6 siklus normal (−0,288) — menciptakan asimetri informasi bawaan!"),
    ], col=C_TEAL, bg=C_TEAL_BG, tfs=11.8, bfs=10.5, space_after=5)

    # Right: Bar Chart + Compact Table 6 LLR/KL
    rect(sb11, 6.95, 1.84, 5.93, 5.06, fc=C_WHITE, ec=C_BORDER, lw=1.0, rounded=True)
    add_picture_fit(sb11, os.path.join(ASSETS, "chart_b11_llr.png"), 7.05, 1.94, 5.73, 3.35)
    make_table(
        sb11, 7.10, 5.38, 5.63, 1.40,
        ["Jalur (Tabel 6)", "ℓ(11)", "ℓ(lainnya)", "D↓ (KL)", "D↑ (KL)"],
        [
            ["Starlink A", "+3,63", "−0,288", "0,71", "0,26"],
            ["Starlink B", "+3,74", "−0,288", "0,74", "0,26"],
            ["Fiber Optic", "+8,48", "−0,288", "1,90", "0,29"],
        ],
        [1.55, 1.02, 1.12, 0.97, 0.97], h_fs=9.6, b_fs=9.6, center_cols=(1, 2, 3, 4)
    )
    set_notes(sb11, "Karena Persamaan (3) hanya memiliki dua nilai keluaran per jalur, komputasi pada Loop Cepat 6 detik cukup mengambil dari lookup table. Perbedaan antara +3,63 dan -0,288 juga menjelaskan asimetri informasi bawaan.")

    # ==================================================================
    # B12 (Slide 19): Pers. (4) & (5) — CUSUM Dua Arah & Contoh Hitung
    # ==================================================================
    sb12 = prs.slides.add_slide(blank)
    backup_slides["B12"] = sb12
    add_backup_chrome(sb12, "B12", "Persamaan (4–5): CUSUM Dua Arah, Tunda Lorden & Contoh Hitung",
                      "ILUSTRASI NUMERIK", C_NAVY,
                      "Sumber: Subbab 2.5.3 Persamaan (4)–(5) & Tabel 6; Page (1954); Lorden (1971); Moustakides (1986).", nav_refs)

    rect(sb12, 0.50, 0.76, 12.38, 0.90, fc=C_BG_SOFT, ec=C_NAVY, lw=1.1, rounded=True)
    add_picture_fit(sb12, os.path.join(ASSETS, "eq_04_05.png"), 0.60, 0.80, 12.18, 0.82)

    # Left: Symbols + Iterative Example Table + Relation
    make_info_box(sb12, 0.50, 1.78, 6.15, 1.72, "Simbol, Tujuan & Hubungan dengan Metode Usulan", [
        ("S_k↓, S_k↑ ≥ 0: ", "akumulasi bukti degradasi & pemulihan; direset ke 0 saat ambang (h↓ atau h↑) tercapai."),
        ("τ ≈ (h / D)·Δt: ", "aproksimasi tunda deteksi Lorden; D↓ = KL(q1‖q0), D↑ = KL(q0‖q1)."),
        ("Tujuan & hubungan: ", "optimal menyaring transien sesaat; menjadi mesin akumulasi sekuensial pada Loop Cepat."),
    ], col=C_NAVY, bg=C_BG_SOFT, tfs=11.5, bfs=10.1, space_after=3)

    textbox(sb12, 0.50, 3.58, 6.15, 0.25, "Contoh Perhitungan Siklus (Starlink A: ℓ(11)=+3,63; ℓ(00)=−0,288; h↓=12,0)",
            fs=10.2, bold=True, color=C_TEAL)
    make_table(
        sb12, 0.50, 3.85, 6.15, 2.38,
        ["Siklus k", "Pola y_k", "ℓ(y_k)", "S_k↓", "S_k↑", "Keputusan"],
        [
            ["2 (transien)", "11", "+3,63", "3,63", "0", "SEHAT (< 12 → diredam)"],
            ["3–4", "00, 00", "−0,288", "3,05", "0", "SEHAT (bukti menyusut)"],
            ["5–6", "11, 11", "+3,63", "10,31", "0", "SEHAT (mendekati 12)"],
            ["7", "11", "+3,63", "13,94 ≥ 12", "0", "EVAKUASI! (reset S↓,S↑←0)"],
            ["8–13", "00 (6×)", "−0,288", "0", "1,73", "DIEVAKUASI (kumpul bukti h↑)"],
        ],
        [1.05, 0.78, 0.72, 0.90, 0.62, 2.08], h_fs=9.2, b_fs=8.9, center_cols=(0, 1, 2, 3, 4)
    )
    rect(sb12, 0.50, 6.32, 6.15, 0.58, fc=C_NAVY_SOFT, ec=C_NAVY, lw=0.9, rounded=True)
    textbox(sb12, 0.62, 6.36, 5.92, 0.50,
            "Verifikasi Tunda Lorden (Tabel 6, h=12, Δt=6s): SL-A τ↓ ≈ (12/0,71)×6 ≈ 101 s; τ↑ ≈ (12/0,26)×6 ≈ 276 s (FO: τ↓ ≈ 38 s; τ↑ ≈ 251 s).",
            fs=9.6, bold=True, color=C_NAVY, valign=MSO_ANCHOR.MIDDLE)

    # Right: CUSUM trace chart
    rect(sb12, 6.82, 1.78, 6.06, 5.12, fc=C_WHITE, ec=C_BORDER, lw=1.0, rounded=True)
    add_picture_fit(sb12, os.path.join(ASSETS, "chart_b12_cusum.png"), 6.90, 1.92, 5.90, 3.65)
    textbox(sb12, 7.00, 5.68, 5.72, 1.12,
            "Keunggulan CUSUM Dua Arah: Satu lonjakan transien pada siklus k=2 langsung tersaring tanpa memicu perpindahan jalur, sedangkan degradasi berkelanjutan (k=5..7) terakumulasi cepat menembus ambang evakuasi.",
            fs=10.2, color=C_GRAY, line_spacing=1.22)
    set_notes(sb12, "Contoh numerik memakai nilai LLR asli Starlink A dari Tabel 6 (+3,63 dan -0,288) untuk memperlihatkan secara konkret bagaimana CUSUM dua arah meredam transien tunggal tetapi mengevakuasi degradasi beruntun.")

    # ==================================================================
    # B13 (Slide 20): Mekanisme Histeresis Asimetris Sekuensial
    # ==================================================================
    sb13 = prs.slides.add_slide(blank)
    backup_slides["B13"] = sb13
    add_backup_chrome(sb13, "B13", "Mekanisme Histeresis Asimetris Sekuensial",
                      "DATA EMPIRIS", C_NAVY,
                      "Sumber: Subbab 1.2.8 & Gambar 4 (rekaman 19 sesi / 105,8–106,0 jam efektif, 13 Nov–3 Des 2026).", nav_refs)

    # Left: Empirical 106-hour bar chart
    rect(sb13, 0.50, 0.80, 6.45, 4.18, fc=C_WHITE, ec=C_BORDER, lw=1.0, rounded=True)
    add_picture_fit(sb13, os.path.join(ASSETS, "chart_b13_histeresis.png"), 0.58, 0.88, 6.30, 4.02)

    # Bottom-left state transition diagram (native editable!)
    rect(sb13, 0.50, 5.12, 6.45, 1.78, fc=C_BG_SOFT, ec=C_NAVY, lw=1.1, rounded=True)
    textbox(sb13, 0.68, 5.20, 6.10, 0.28, "Zona Penyangga Status Jalur (Histeresis Asimetris)", fs=11.5, bold=True, color=C_NAVY)
    rect(sb13, 0.72, 5.66, 1.75, 0.96, fc=C_TEAL, rounded=True, radius=0.18)
    textbox(sb13, 0.72, 5.66, 1.75, 0.96, "SEHAT\n(Aktif)", fs=12.5, bold=True, color=C_WHITE, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)
    rect(sb13, 4.98, 5.66, 1.75, 0.96, fc=C_RED, rounded=True, radius=0.18)
    textbox(sb13, 4.98, 5.66, 1.75, 0.96, "DIEVAKUASI\n(Tahan baru)", fs=12.0, bold=True, color=C_WHITE, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)
    arrow_shape(sb13, 2.55, 5.80, 2.35, 0.22, "right", C_RED)
    textbox(sb13, 2.55, 5.54, 2.35, 0.26, "Evakuasi cepat: S↓ ≥ h↓(t)", fs=9.3, bold=True, color=C_RED, align=PP_ALIGN.CENTER)
    arrow_shape(sb13, 2.55, 6.26, 2.35, 0.22, "left", C_TEAL)
    textbox(sb13, 2.55, 6.48, 2.35, 0.26, "Pulih hati-hati: S↑ ≥ h↑(t) > h↓", fs=9.3, bold=True, color=C_TEAL, align=PP_ALIGN.CENTER)

    # Right: Comparison table & key synthesis
    make_table(
        sb13, 7.15, 0.80, 5.73, 3.05,
        ["Aturan Histeresis", "Sifat Ambang", "Starlink A (105,8 jam)", "FO (106,0 jam)"],
        [
            ["k-sampel berturut\n(k = 3)", "Hitungan k tetap,\nsimetris", "387 kali\n(3,66 / jam)", "45 kali"],
            ["CUSUM Simetris\n(h↓ = h↑ = 12)", "Sekuensial,\nambang sama", "79 kali\n(0,75 / jam)", "37 kali"],
            ["CUSUM Asimetris\n(h↓=12, h↑=48)", "Sekuensial,\npulih 4× ketat", "60 kali\n(0,57 / jam)", "36 kali\n(FP = 0,00/jam)"],
        ],
        [1.75, 1.48, 1.35, 1.15], h_fs=9.8, b_fs=9.5, highlight_last=True, center_cols=(2, 3)
    )
    make_info_box(sb13, 7.15, 4.02, 5.73, 2.88, "Mengapa Perlu Naik dari Asimetris Tetap ke Adaptif?", [
        ("Efektivitas redaman flapping: ", "CUSUM asimetris menurunkan transisi Starlink A 84,5% (387→60) dan Starlink B 84,4% (320→50) dibanding k-sampel."),
        ("Ketajaman pada FO: ", "laju alarm palsu bersih pada jalur FO = 0,00 / jam (data bersih 11 hari)."),
        ("Celah yang diselesaikan di B14: ", "pada rekaman di atas rasio 4× masih ditetapkan tetap; pada metode usulan, rasio h↑/h↓ diturunkan otomatis dari headroom H."),
    ], col=C_TEAL, bg=C_TEAL_BG, tfs=12.0, bfs=10.6, space_after=6)
    set_notes(sb13, "Grafik kiri menampilkan data empiris 19 sesi (~106 jam) sesuai Gambar 4 proposal: histeresis asimetris sekuensial memangkas flapping hingga 84,5% dibanding k-sampel berturut.")

    # ==================================================================
    # B14 (Slide 21): Pers. (6–9) — Penurunan Ambang Adaptif & Headroom
    # ==================================================================
    sb14 = prs.slides.add_slide(blank)
    backup_slides["B14"] = sb14
    add_backup_chrome(sb14, "B14", "Persamaan (6–9): Penurunan Ambang Adaptif & Headroom",
                      "INTI NOVELTY", C_TEAL,
                      "Sumber: Subbab 2.5.4 Persamaan (6)–(9) proposal_baru.docx; Lorden (1971); Little (1961).", nav_refs)

    # Two stacked crisp equation banners (6-7 and 8-9)
    rect(sb14, 0.50, 0.74, 12.38, 0.90, fc=C_BG_SOFT, ec=C_NAVY, lw=1.0, rounded=True)
    add_picture_fit(sb14, os.path.join(ASSETS, "eq_06_07.png"), 0.62, 0.78, 12.14, 0.82)

    rect(sb14, 0.50, 1.72, 12.38, 0.96, fc=C_TEAL_BG, ec=C_TEAL, lw=1.2, rounded=True)
    add_picture_fit(sb14, os.path.join(ASSETS, "eq_08_09.png"), 0.62, 1.76, 12.14, 0.88)

    # Left: Symbols + Purpose + Numerical comparison (Loose vs Tight Headroom)
    make_info_box(sb14, 0.50, 2.80, 6.45, 2.18, "Simbol Inti & Tujuan Penurunan Analitis", [
        ("H_t, β(H): ", "fraksi headroom jalur sehat & bobot kelangkaan kapasitas (β0 skala konversi, ε_H > 0 pengaman)."),
        ("λ, w_i, E[min(L,G)]: ", "laju koneksi baru, porsi bobot jalur i, lama paparan rata-rata (≈ L·G/(L+G), L = K/λ)."),
        ("c_i, τ_fp, τ_ev, ν↓/ν↑: ", "kapasitas jalur i, durasi evakuasi palsu, jendela pulih palsu, laju kejadian."),
        ("Tujuan & hubungan: ", "mengganti tebakan heuristik dengan ambang adaptif [h_min, h_max] yang diperbarui Loop Lambat tiap 2 mnt."),
    ], col=C_NAVY, bg=C_BG_SOFT, tfs=11.5, bfs=9.9, space_after=3)

    make_info_box(sb14, 0.50, 5.08, 6.45, 1.84, "Contoh Numerik Ilustratif: Dampak Pergeseran Headroom H_t", [
        ("Jam Normal (C_sehat=200, B=80 Mbps → H=0,60): ", "β(H) kecil → h↓* lebih rendah (evakuasi cepat) & h↑* tinggi (pulih ekstra hati-hati, zona penyangga lebar)."),
        ("Jam Sibuk (C_sehat=160, B=144 Mbps → H=0,10): ", "β(H) melonjak ≈3,8× (ε_H=0,08) → karena β(H) di pembilang Pers. (8) & penyebut Pers. (9), h↓* naik (+ln 3,8 ≈ +1,33) dan h↑* turun (−1,33) → asimetri menyempit otomatis!"),
    ], col=C_TEAL, bg=C_TEAL_BG, tfs=11.3, bfs=9.9, space_after=4)

    # Right: Headroom adaptation chart
    rect(sb14, 7.12, 2.80, 5.76, 4.12, fc=C_WHITE, ec=C_BORDER, lw=1.0, rounded=True)
    add_picture_fit(sb14, os.path.join(ASSETS, "chart_b14_headroom.png"), 7.18, 2.88, 5.64, 3.12)
    textbox(sb14, 7.26, 6.06, 5.48, 0.78,
            "Sifat kunci matematis: β(H) berada di pembilang h↓* sekaligus penyebut h↑*, sehingga kelangkaan kapasitas otomatis merapatkan kedua ambang tanpa mengubah struktur CUSUM.",
            fs=9.8, bold=True, color=C_NAVY, line_spacing=1.18)
    set_notes(sb14, "Slide ini menyajikan inti matematis kebaruan tesis: Persamaan (6) hingga (9). Perhatikan letak beta(H) yang berlawanan posisi pada Persamaan (8) dan (9), yang menjamin asimetri menyempit otomatis ketika headroom menipis.")

    # ==================================================================
    # B15 (Slide 22): Pers. (10) — Peta Aksi SRLG & Kuantisasi Rasio PCC
    # ==================================================================
    sb15 = prs.slides.add_slide(blank)
    backup_slides["B15"] = sb15
    add_backup_chrome(sb15, "B15", "Persamaan (10): Peta Aksi SRLG dan Kuantisasi Rasio PCC",
                      "ILUSTRASI NUMERIK", C_NAVY,
                      "Sumber: Subbab 2.5.5 Persamaan (10) proposal_baru.docx; Cui et al. (2002).", nav_refs)

    rect(sb15, 0.50, 0.76, 12.38, 0.90, fc=C_BG_SOFT, ec=C_NAVY, lw=1.1, rounded=True)
    add_picture_fit(sb15, os.path.join(ASSETS, "eq_10.png"), 0.65, 0.80, 12.08, 0.82)

    # Left: 3 SRLG Action Map Rules + Symbols
    make_info_box(sb15, 0.50, 1.80, 6.10, 2.52, "Tiga Aturan Peta Aksi Sadar Risiko Bersama (SRLG)", [
        ("Aturan 1 (Starlink dievakuasi): ", "porsi beban dialihkan ke Fiber Optic (FO), BUKAN ke Starlink lainnya yang berbagi risiko cuaca/satelit."),
        ("Aturan 2 (FO dievakuasi): ", "porsi beban FO dibagi proporsional ke jalur Starlink yang berstatus SEHAT."),
        ("Aturan 3 (Semua jalur dievakuasi): ", "bobot nominal w_0 dipertahankan karena tidak tersedia alternatif jalur lebih baik."),
    ], col=C_NAVY, bg=C_BG_SOFT, tfs=12.0, bfs=10.6, space_after=6)

    make_info_box(sb15, 0.50, 4.46, 6.10, 2.44, "Penjelasan Simbol, Tujuan & Hubungan dengan Usulan", [
        ("m_t, m_j(t^-): ", "pemetaan bucket j ∈ {1..N} saat ini vs pemetaan sebelum transisi."),
        ("n_i = Q_N(w_i): ", "kuantisasi bobot target kontinu w_i menjadi jumlah bucket bulat (∑ n_i = N)."),
        ("Tujuan & hubungan: ", "meminimalkan jumlah aturan mangle yang ditulis ke router (menekan F & menghindari pengocokan ruang hash); berlaku umum untuk PCC maupun nftables."),
    ], col=C_TEAL, bg=C_TEAL_BG, tfs=12.0, bfs=10.5, space_after=5)

    # Right: Native visual example (N = 3, 1:1:1 -> 2:0:1)
    rect(sb15, 6.82, 1.80, 6.06, 5.10, fc=C_WHITE, ec=C_BORDER, lw=1.1, rounded=True)
    textbox(sb15, 7.02, 1.92, 5.66, 0.32, "Contoh Studi Kasus Kuantisasi Perubahan Minimal (N = 3)",
            fs=12.5, bold=True, color=C_NAVY)

    # State 1: Normal 1:1:1
    textbox(sb15, 7.02, 2.38, 5.66, 0.26, "Sebelum Transisi — Semua SEHAT (w = 1/3 : 1/3 : 1/3)", fs=10.5, bold=True, color=C_GRAY)
    for bi, (lbl, bg, col) in enumerate([("3/0 → FO", C_TEAL_BG, C_TEAL), ("3/1 → SL-A", C_NAVY_SOFT, C_NAVY), ("3/2 → SL-B", C_NAVY_SOFT, C_NAVY)]):
        bx = 7.02 + bi * 1.92
        rect(sb15, bx, 2.68, 1.78, 0.72, fc=bg, ec=col, lw=1.2, rounded=True)
        textbox(sb15, bx, 2.68, 1.78, 0.72, lbl, fs=12.0, bold=True, color=C_NAVY, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)

    arrow_shape(sb15, 9.73, 3.48, 0.24, 0.38, "down", C_RED)
    textbox(sb15, 10.05, 3.52, 2.65, 0.32, "SL-A DIEVAKUASI → alih ke FO", fs=10.0, bold=True, color=C_RED)

    # State 2: Evacuated 2:0:1
    textbox(sb15, 7.02, 3.92, 5.66, 0.26, "Sesudah Transisi — SL-A DIEVAKUASI (w = 2/3 : 0 : 1/3)", fs=10.5, bold=True, color=C_NAVY)
    for bi, (lbl, sub, bg, col) in enumerate([
        ("3/0 → FO", "Tetap", C_TEAL_BG, C_TEAL),
        ("3/1 → FO", "Diubah (1 remap!)", C_RED_BG, C_RED),
        ("3/2 → SL-B", "Tetap", C_NAVY_SOFT, C_NAVY),
    ]):
        bx = 7.02 + bi * 1.92
        rect(sb15, bx, 4.22, 1.78, 0.94, fc=bg, ec=col, lw=1.4 if bi == 1 else 1.1, rounded=True)
        textbox(sb15, bx, 4.28, 1.78, 0.44, lbl, fs=12.0, bold=True, color=C_NAVY, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)
        textbox(sb15, bx, 4.72, 1.78, 0.36, sub, fs=9.5, bold=(bi == 1), color=col, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)

    rect(sb15, 7.02, 5.36, 5.66, 1.34, fc=C_BG_SOFT, ec=C_BORDER, lw=0.9, rounded=True)
    bullets(sb15, 7.16, 5.44, 5.38, 1.20, [
        ("Minimum perubahan: ", "hanya 1 dari 3 kelompok (3/1) yang diperbarui via API-SSL."),
        ("Kompatibel N lebih besar: ", "persamaan sama berlaku untuk N = 9 atau N = 12 bila diperlukan resolusi bobot lebih halus."),
        ("Aman sesi aktif: ", "koneksi lama tetap tuntas alami pada gateway awal (NAT)."),
    ], fs=9.8, space_after=3)
    set_notes(sb15, "Persamaan (10) memastikan setiap pembaruan rasio memilih pemetaan hash baru dengan jarak Hamming terkecil terhadap pemetaan sebelumnya, sehingga penulisan ke aktuator seminimal mungkin.")

    # ==================================================================
    # B16 (Slide 23): Data Empiris Studi Pendahuluan
    # ==================================================================
    sb16 = prs.slides.add_slide(blank)
    backup_slides["B16"] = sb16
    add_backup_chrome(sb16, "B16", "Data Empiris Studi Pendahuluan (45 & 106 Jam Produksi)",
                      "DATA EMPIRIS", C_NAVY,
                      "Sumber: Kolektor read-only lokasi penelitian (5 sesi awal ~45 jam & 19 sesi lanjutan ~106 jam, 13 Nov–3 Des 2026).", nav_refs)

    rect(sb16, 0.50, 0.78, 12.38, 3.55, fc=C_WHITE, ec=C_BORDER, lw=1.0, rounded=True)
    add_picture_fit(sb16, os.path.join(ASSETS, "chart_b16_empiris.png"), 0.62, 0.84, 12.14, 3.42)

    # Bottom summary table of all 4 empirical findings
    make_table(
        sb16, 0.50, 4.48, 12.38, 2.44,
        ["Aspek Temuan Empiris", "Data Terukur di Lokasi Penelitian", "Pelajaran bagi Desain Metode Usulan"],
        [
            ["1. Korelasi SRLG dua Starlink", "P(SL-B buruk | SL-A buruk) = 0,64 (rentang 0,57–0,78; ≈86× dasar)", "Peta aksi wajib mengarahkan evakuasi Starlink ke FO, bukan Starlink lain."],
            ["2. Degradasi FO & Beban Puncak", "Sesi 17–18 Nov: 57% siklus buruk dari FO; beban 110 / puncak 174 Mbps vs FO 82 Mbps", "FO juga harus dipantau CUSUM; kapasitas Starlink wajib dipulihkan saat sehat."],
            ["3. Sesi 13 Nov (Degradasi Nyata)", "PCC statis E=6,62% → k-sampel 6,24% (F=55/jam) → CUSUM sim. 1,53% (16,9) → ×4: 0,18% (1,6)", "Histeresis asimetris sekuensial sangat efektif menekan E dan F secara bersamaan."],
            ["4. Sesi 25 Nov (Transien ~4 dtk)", "PCC statis E=1,71% → ×1: 1,69% (U=3,2%) → ×4: 1,60% (U=12%) → ×8: 1,52% (U=21%)", "Asimetri tetap berisiko boros kapasitas sehat → perlu ambang adaptif berbasis headroom."],
        ],
        [2.75, 5.10, 4.53], h_fs=9.8, b_fs=9.4
    )
    set_notes(sb16, "Seluruh angka pada slide ini merupakan data empiris nyata dari kolektor read-only di lokasi penelitian pada November hingga Desember 2026—bukan hasil uji fase aktif yang masih akan dilaksanakan.")

    # ==================================================================
    # B17 (Slide 24): Analisis Trade-Off antara E, U, dan F
    # ==================================================================
    sb17 = prs.slides.add_slide(blank)
    backup_slides["B17"] = sb17
    add_backup_chrome(sb17, "B17", "Analisis Trade-Off Paparan (E), Kapasitas (U), & Osilasi (F)",
                      "DATA EMPIRIS", C_NAVY,
                      "Sumber: Subbab 2.5.4 & Gambar 10 proposal_baru.docx (sapuan rasio h↑/h↓ pada 5 sesi awal ~45 jam).", nav_refs)

    rect(sb17, 0.50, 0.80, 6.65, 6.08, fc=C_WHITE, ec=C_BORDER, lw=1.0, rounded=True)
    add_picture_fit(sb17, os.path.join(ASSETS, "chart_b17_tradeoff.png"), 0.58, 0.90, 6.50, 4.45)
    textbox(sb17, 0.68, 5.44, 6.30, 1.32,
            "Pembacaan Kurva Empiris (Subbab 2.5.4): Pada gabungan 5 sesi, perbaikan E hampir habis setelah rasio ×2 (0,90% → 0,85% di ×8), sementara U terus membengkak (3,5% → 8,7%). Sebaliknya pada 13 Nov, rasio ×4 masih memangkas E secara tajam (1,53% → 0,18%). Titik lutut bergeser menurut kondisi!",
            fs=10.0, color=C_INK, line_spacing=1.22)

    make_info_box(sb17, 7.35, 0.80, 5.53, 2.05, "Hubungan Segitiga Trade-Off (E – U – F)", [
        ("E vs U: ", "memperbesar asimetri (h↑ ≫ h↓) menekan paparan E, tetapi menaikkan kapasitas sehat yang tertahan U."),
        ("F vs Sensitivitas: ", "ambang terlalu kecil (seperti k-sampel) menaikkan osilasi F drastis (55/jam pada 13 Nov) tanpa banyak menurunkan E."),
    ], col=C_NAVY, bg=C_BG_SOFT, tfs=12.2, bfs=10.8, space_after=6)

    make_info_box(sb17, 7.35, 3.00, 5.53, 2.00, "Peran Ambang Adaptif dalam Memilih Titik Operasi", [
        ("Headroom longgar: ", "biaya U murah → sistem memilih rasio lebih besar untuk meminimalkan E dan F."),
        ("Headroom terbatas: ", "biaya U mahal → sistem otomatis memperkecil rasio agar U tidak membengkak (menghindari kasus U=21%)."),
    ], col=C_TEAL, bg=C_TEAL_BG, tfs=12.2, bfs=10.8, space_after=6)

    rect(sb17, 7.35, 5.16, 5.53, 1.72, fc=C_NAVY_SOFT, ec=C_NAVY, lw=1.1, rounded=True)
    textbox(sb17, 7.52, 5.24, 5.20, 0.28, "CARA MEMBANDINGKAN SECARA ADIL (H1)", fs=10.5, bold=True, color=C_NAVY)
    textbox(sb17, 7.52, 5.54, 5.20, 1.26,
            "Agar perbandingan tidak bias oleh pilihan parameter tunggal, uji H1 membandingkan E pada tingkat U yang setara melalui sapuan kurva E–U (menempatkan Skenario E: FO+failover sebagai acuan batas).",
            fs=10.6, color=C_INK, line_spacing=1.24)
    set_notes(sb17, "Slide ini memperlihatkan data empiris pergeseran titik lutut kurva E-U dari Subbab 2.5.4: tidak ada satu rasio tetap yang optimal di semua kondisi, sehingga pemilihan titik operasi harus dilakukan secara adaptif.")

    # ==================================================================
    # B18 (Slide 25): Variabel dan Skenario Pengujian Terperinci
    # ==================================================================
    sb18 = prs.slides.add_slide(blank)
    backup_slides["B18"] = sb18
    add_backup_chrome(sb18, "B18", "Variabel Penelitian dan Skenario Pengujian Terperinci",
                      "RANCANGAN UJI", C_NAVY,
                      "Sumber: Subbab 2.6.1–2.6.4, Tabel 7 (Variabel), dan Tabel 8 (Skenario A–E).", nav_refs)

    # Left: Tabel 8 Skenario A-E + Controlled test
    textbox(sb18, 0.50, 0.76, 6.30, 0.26, "Lima Skenario Pengujian (Tabel 8)", fs=12.0, bold=True, color=C_NAVY)
    make_table(
        sb18, 0.50, 1.06, 6.30, 3.60,
        ["Kode", "Skenario", "Konfigurasi"],
        [
            ["A", "Baseline", "PCC statis rasio tetap 1:1:1 (eksisting lokasi penelitian)."],
            ["B", "Histeresis k-sampel", "Status berubah setelah k sampel berturut (k=3; sensitivitas k↑=m·k↓)."],
            ["C", "CUSUM Simetris", "CUSUM dua arah dengan h↑ = h↓ & peta aksi identik dgn D."],
            ["D", "Usulan", "CUSUM dua arah + ambang adaptif (λ, L, H) + SRLG + kuantisasi minimal."],
            ["E", "Acuan Batas", "FO utama + failover Starlink (pematok batas kurva E–U, bukan kandidat)."],
        ],
        [0.62, 1.68, 4.00], h_fs=9.8, b_fs=9.5, center_cols=(0,)
    )
    make_info_box(sb18, 0.50, 4.82, 6.30, 2.08, "Skenario Pengujian Terkendali Pelengkap (Subbab 2.6.3)", [
        ("3 Pola Injeksi (tc/netem pada jam sepi): ", "(1) transien periodik 15 dtk Starlink, (2) degradasi lambat rain fade, (3) degradasi simultan SL-A & SL-B."),
        ("Emulasi headroom sempit: ", "antrean pembatas untuk menguji pengecilan asimetri saat kapasitas ketat."),
        ("Uji portabilitas 2 aktuator: ", "diulang identik pada PCC RouterOS dan Linux nftables (jhash)."),
    ], col=C_TEAL, bg=C_TEAL_BG, tfs=11.5, bfs=10.1, space_after=4)

    # Right: Tabel 7 Variables
    textbox(sb18, 7.00, 0.76, 5.88, 0.26, "Pemetaan Variabel Penelitian (Tabel 7)", fs=12.0, bold=True, color=C_NAVY)
    make_table(
        sb18, 7.00, 1.06, 5.88, 4.30,
        ["Jenis Variabel", "Rincian Operasional"],
        [
            ["Variabel Bebas", "4 kebijakan rasio (A, B, C, D) + analisis sensitivitas asimetri tetap ×2, ×4, ×8."],
            ["Variabel Terikat", "Paparan E, kapasitas tertahan U, frekuensi rekonfigurasi F/jam, tunda evakuasi & pulih, alarm palsu, serta QoS klien (delay, jitter, packet loss, throughput)."],
            ["Variabel Kontrol", "Lokasi, Δt ≈ 6 dtk, M = 2 target, jumlah kelompok N, rasio nominal, durasi; aliran probe identik pada replay & shadow mode."],
            ["Variabel Penyerta\n(Stratifikasi)", "Cuaca (cerah/hujan), jam sibuk/normal, headroom aktual, dan laju koneksi baru λ (dicatat tanpa dimanipulasi)."],
        ],
        [1.55, 4.33], h_fs=10.0, b_fs=9.8
    )
    rect(sb18, 7.00, 5.50, 5.88, 1.40, fc=C_NAVY_SOFT, ec=C_NAVY, lw=1.0, rounded=True)
    textbox(sb18, 7.16, 5.58, 5.56, 1.24,
            "Prosedur Pelabelan Episode (Subbab 2.6.4): Episode degradasi dilabeli dari fraksi siklus buruk (pola 11 pada seluruh target) dalam jendela 60 detik berikutnya, lalu disandingkan dengan catatan cuaca dan headroom untuk audit objektif.",
            fs=10.0, color=C_INK, line_spacing=1.22)
    set_notes(sb18, "Rincian lengkap Tabel 7 dan Tabel 8 proposal, termasuk pengujian terkendali pelengkap dengan tc/netem yang sekaligus memvalidasi portabilitas metode pada dua aktuator berbeda.")

    # ==================================================================
    # B19 (Slide 26): Metode Analisis Statistik & Pengujian Hipotesis
    # ==================================================================
    sb19 = prs.slides.add_slide(blank)
    backup_slides["B19"] = sb19
    add_backup_chrome(sb19, "B19", "Metode Analisis Statistik dan Pengujian Hipotesis",
                      "ANALISIS DATA", C_NAVY,
                      "Sumber: Subbab 2.7.1–2.7.5 dan Tabel 9 (Uji Hipotesis) proposal_baru.docx.", nav_refs)

    # Top: 4-step statistical workflow
    stat_steps = [
        (0.50, "1. Analisis Deskriptif", "Rerata, median, SD, rentang E, U, F, QoS, deret waktu CUSUM, & kurva E–U."),
        (3.65, "2. Uji Normalitas", "Shapiro–Wilk (p > 0,05 → parametrik; p ≤ 0,05 → non-parametrik)."),
        (6.80, "3. Uji Hipotesis (α=0,05)", "Uji-t berpasangan / Wilcoxon (data berpasangan); Mann–Whitney U (produksi)."),
        (9.95, "4. Efek & Stratifikasi", "Cohen's d / r, CI bootstrap 95%, audit F, & strata cuaca / sibuk / headroom."),
    ]
    for sx, st, sd in stat_steps:
        rect(sb19, sx, 0.82, 2.93, 1.38, fc=C_BG_SOFT, ec=C_NAVY, lw=1.1, rounded=True)
        textbox(sb19, sx + 0.10, 0.90, 2.73, 0.30, st, fs=11.8, bold=True, color=C_NAVY)
        textbox(sb19, sx + 0.10, 1.24, 2.73, 0.90, sd, fs=10.3, color=C_INK, line_spacing=1.18)
    for ax_x in (3.45, 6.60, 9.75):
        arrow_shape(sb19, ax_x, 1.40, 0.17, 0.22, "right", C_TEAL)

    # Middle: Tabel 9 Exact Hypothesis Testing Matrix
    textbox(sb19, 0.50, 2.38, 12.38, 0.28, "Matriks Pengujian Hipotesis (Tabel 9)", fs=12.5, bold=True, color=C_NAVY)
    make_table(
        sb19, 0.50, 2.70, 12.38, 1.90,
        ["Hipotesis", "Pasangan & Variabel yang Dibandingkan", "Uji Statistik", "Kriteria Penerimaan (α = 0,05)"],
        [
            ["H1 (Evaluasi Metode)", "E (pada U setara via kurva E–U) dan F per jam:\nSkenario D vs B dan Skenario D vs C", "Uji-t berpasangan (normal) atau\nWilcoxon signed-rank (tidak normal)", "p < 0,05 dengan arah E_D < E_B, E_C dan F_D < F_B, F_C + ukuran efek bermakna."],
            ["H2 (Evaluasi Implementasi)", "E dan QoS klien per jam (delay, jitter, loss, throughput; U dilaporkan): Skenario D vs A", "Uji-t berpasangan / Wilcoxon (replay/shadow); Mann–Whitney U (produksi berurutan)", "p < 0,05 dengan E, delay, jitter, loss lebih rendah & throughput lebih tinggi."],
        ],
        [2.05, 3.85, 3.10, 3.38], h_fs=10.0, b_fs=9.8
    )

    # Bottom two cards: Flapping Audit & Environmental Stratification
    make_info_box(sb19, 0.50, 4.80, 5.98, 2.10, "Analisis Frekuensi Perubahan Status (Subbab 2.7.4)", [
        ("Garis waktu berdampingan: ", "membandingkan status & pemetaan B, C, dan D pada aliran probe yang sama."),
        ("Pemisahan komponen F: ", "pada replay F = transisi status/jam; pada fase aktif F mencatat seluruh remap hash ke aktuator (transisi status & bobot nominal dilaporkan terpisah)."),
    ], col=C_NAVY, bg=C_BG_SOFT, tfs=12.0, bfs=10.5, space_after=5)

    make_info_box(sb19, 6.72, 4.80, 6.16, 2.10, "Analisis Stratifikasi Lingkungan (Subbab 2.7.5)", [
        ("Strata Headroom (Uji Klaim Inti): ", "headroom longgar vs langka — memverifikasi pengecilan asimetri saat kapasitas menipis."),
        ("Strata Cuaca & Jam Sibuk: ", "hujan vs cerah (gangguan atmosfer LEO) dan jam sibuk vs normal (kongesti FO) untuk menguji konsistensi keunggulan sistem."),
    ], col=C_TEAL, bg=C_TEAL_BG, tfs=12.0, bfs=10.5, space_after=5)
    set_notes(sb19, "Analisis data tidak berhenti pada nilai p kurang dari 0,05, tetapi dilengkapi ukuran efek (Cohen's d atau r), interval kepercayaan bootstrap 95%, serta analisis stratifikasi cuaca, jam sibuk, dan headroom.")

    # ==================================================================
    # B20 (Slide 27): Batasan Penelitian dan Referensi Kunci
    # ==================================================================
    sb20 = prs.slides.add_slide(blank)
    backup_slides["B20"] = sb20
    add_backup_chrome(sb20, "B20", "Batasan Penelitian dan Referensi Utama",
                      "BATASAN & PUSTAKA", C_NAVY,
                      "Sumber: Subbab 1.7 (Batasan Masalah) dan Daftar Pustaka (37 pustaka; 56,8% terbitan ≥2021) proposal_baru.docx.", nav_refs)

    make_info_box(sb20, 0.50, 0.80, 5.75, 6.08, "Batasan Masalah (Subbab 1.7)", [
        ("1. Topologi 3 WAN: ", "terbatas pada 1 FO IndiHome + 2 LEO Starlink (4G/5G & GEO belum divalidasi)."),
        ("2. Observasi aktif M = 2: ", "/ping 1 paket ke 2 target publik per WAN, tanpa telemetri internal Starlink."),
        ("3. Aproksimasi Lorden: ", "ambang diturunkan dari aproksimasi orde-pertama; MDP eksak di luar cakupan."),
        ("4. Aktuator uji: ", "implementasi utama PCC RouterOS MikroTik & pembanding nftables Linux (mode bayangan)."),
        ("5. Skala lokasi: ", "satu RT/RW Net komersial skala rumah tangga (belum generalisasi skala enterprise)."),
        ("6. Koneksi baru saja: ", "tanpa migrasi sesi aktif maupun MPTCP bagi koneksi berjalan."),
        ("7. Keamanan API: ", "dibatasi pada pembatasan akses API-SSL di jaringan manajemen."),
    ], col=C_NAVY, bg=C_BG_SOFT, tfs=12.5, bfs=10.6, space_after=7)

    # Right: Selected Core References (exact APA from Daftar Pustaka proposal_baru.docx)
    rect(sb20, 6.45, 0.80, 6.43, 6.08, fc=C_WHITE, ec=C_BORDER, lw=1.0, rounded=True)
    textbox(sb20, 6.65, 0.90, 6.05, 0.30, "Referensi Utama Pilihan (dari 37 Pustaka Proposal)", fs=12.5, bold=True, color=C_NAVY)
    refs = [
        "Alhabo, M., & Zhang, L. (2018). Load-dependent handover margin for throughput enhancement and load balancing in HetNets. IEEE Access.",
        "Ali, H., Abouelatta, M. A., & Youssef, K. Y. (2025). Dynamic Connectivity Hub: Multiple ISPs smart aggregation. IEEE Access.",
        "Amalia, E. R., et al. (2022). Computer network design and implementation using PCC & failover. Procedia Computer Science.",
        "Cao, Z., Wang, Z., & Zegura, E. (2000). Performance of hashing-based schemes for Internet load balancing. IEEE INFOCOM.",
        "Cui, W., Stoica, I., & Katz, R. H. (2002). Backup path allocation based on a link failure probability model. IEEE INFOCOM.",
        "Garcia, J., Sundberg, S., & Brunstrom, A. (2025). A detailed characterization of Starlink one-way delay. ACM LEO-NET.",
        "Hammer, S. M., et al. (2024). Starlink performance through the edge router lens. ACM LEO-NET.",
        "Juan, E., et al. (2022). Handover solutions for 5G low-earth orbit satellite networks. IEEE Access.",
        "Little, J. D. C. (1961). A proof for the queuing formula: L = λW. Operations Research, 9(3), 383–387.",
        "Lorden, G. (1971). Procedures for reacting to a change in distribution. Annals of Mathematical Statistics, 42(6).",
        "Ma, S., et al. (2023). Network characteristics of LEO satellite constellations: A Starlink-based measurement. IEEE INFOCOM.",
        "Natarajan, P., et al. (2009). Concurrent multipath transfer during path failure. Computer Communications.",
        "Page, E. S. (1954). Continuous inspection schemes. Biometrika, 41(1–2), 100–115.",
        "Tournaire, T., Castel-Taleb, H., & Hyon, E. (2023). Optimal thresholds in cloud auto-scaling. ACM TOMPECS.",
        "Troia, S., et al. (2025). A comprehensive survey on software-defined WANs. IEEE Comms. Surveys & Tutorials.",
        "Ullah, M. A., et al. (2025). Impact of weather on satellite communications (Starlink). [Preprint].",
    ]
    bullets(sb20, 6.65, 1.26, 6.08, 5.54, refs, fs=8.8, color=C_INK, space_after=3.5, line_spacing=1.12, bullet_char="• ")
    set_notes(sb20, "Slide penutup backup merangkum tujuh batasan masalah sesuai Subbab 1.7 serta referensi kunci yang menopang setiap klaim pada presentasi utama dan backup slides.")

    # ==================================================================
    # WIRE ALL INTERACTIVE HYPERLINKS
    # ==================================================================
    for sh, target_key in nav_refs:
        if target_key == "menu":
            sh.click_action.target_slide = s_menu
        elif target_key == "main":
            sh.click_action.target_slide = main_slides[-1]  # Slide 6 (Target & Kontribusi)

    for code, btn in menu_buttons.items():
        if code in backup_slides:
            btn.click_action.target_slide = backup_slides[code]

    # Audit Main Presentation speaker notes word count (must stay <= 5 minutes!)
    main_words = 0
    print("=== MAIN PRESENTATION SPEAKER NOTES DURATION AUDIT ===")
    for idx, sl in enumerate(main_slides):
        txt = sl.notes_slide.notes_text_frame.text.strip()
        wc = len(txt.split())
        main_words += wc
        print(f"  Slide {idx+1}: {wc:3d} words (~{wc/135*60:4.0f} s)")
    est_min = main_words / 135.0
    print(f"TOTAL MAIN PRESENTATION: {main_words} words ≈ {est_min:.2f} minutes (target <= 5.00 min)")
    print(f"TOTAL SLIDES IN DECK: {len(prs.slides)} (6 Main + 1 Backup Menu + 20 Backup)")

    try:
        prs.save(OUT_PPTX)
        print("Saved PPTX:", OUT_PPTX)
    except PermissionError:
        alt = OUT_PPTX.replace(".pptx", "_Visual.pptx")
        prs.save(alt)
        print("LOCKED_FALLBACK Saved PPTX:", alt)


if __name__ == "__main__":
    build_all()
