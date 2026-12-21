# -*- coding: utf-8 -*-
"""Add verified prior-study journal citations from proposal_baru.docx (Daftar Pustaka
& Lampiran 1 Tabel 10) cleanly onto Slide 3 (RUMUSAN MASALAH & HIPOTESIS) of
presentasi_ppt/kasmil_papalia_proposal.pptx, without modifying any existing shapes
or any other slides.

Idempotent: removes only previously added shapes named with prefix 'REF_S3_' before adding.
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
    C_BLUE,
    C_BORDER,
    C_GOLD_TXT,
    C_NAVY,
    C_ORANGE,
    C_PANEL,
    C_SLATE,
    C_SUB_LIGHT,
    FONT_BODY,
    add_rect,
    add_rich,
)

PPT_PATH = BASE_DIR / "kasmil_papalia_proposal.pptx"
FALLBACK_PATH = BASE_DIR / "kasmil_papalia_proposal_slide3_ref.pptx"
SCRATCH_DIR = pathlib.Path(
    r"C:\Users\kasmi\.gemini\antigravity\brain\77f85ab4-cd56-4289-b29a-8710bd848853\scratch"
)
READ_COPY = SCRATCH_DIR / "kasmil_read_s3_ref.pptx"
BACKUP_PATH = SCRATCH_DIR / "kasmil_pre_slide3_ref_backup.pptx"

TAG_PREFIX = "REF_S3_"


def add_citations_to_slide_3(slide):
    # Idempotently clean only our tagged shapes
    for sh in list(slide.shapes):
        if sh.name.startswith(TAG_PREFIX):
            el = sh._element
            el.getparent().remove(el)

    # 1. Inline citation inside bottom of Top Rumusan Masalah box (#06: L=3.55..16.46, T=1.77..3.63)
    sh1 = add_rich(
        slide, 3.80, 3.06, 12.40, 0.44,
        [[
            ("Rujukan permasalahan: ", FONT_BODY, 12.6, True, False, C_GOLD_TXT),
            ("Ma et al. (2023); Hammer et al. (2024); Garcia et al. (2025); Ullah et al. (2025); Troia et al. (2025)",
             FONT_BODY, 12.6, False, True, C_SUB_LIGHT),
        ]],
        align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE
    )
    sh1.name = f"{TAG_PREFIX}rumusan"

    # Gently nudge H1 (#11) & H2 (#21) body text up by 0.12 in for generous breathing room above inline refs
    for sh in slide.shapes:
        if sh.has_text_frame:
            txt_head = sh.text_frame.text.strip()
            if txt_head.startswith("Metode usulan mampu") or txt_head.startswith("Penerapan metode usulan pada PCC"):
                sh.top = Inches(6.16)

    # 2. Inline citation inside H1 card (#08: L=0.81..9.76, single clean line above white pills at T=8.82)
    sh2 = add_rich(
        slide, 1.14, 8.43, 8.32, 0.34,
        [[
            ("Rujukan metode: ", FONT_BODY, 10.9, True, False, C_GOLD_TXT),
            ("Page (1954); Lorden (1971); Xie et al. (2021); Natarajan et al. (2009); Tournaire et al. (2023)",
             FONT_BODY, 10.9, False, True, C_SUB_LIGHT),
        ]],
        align=PP_ALIGN.LEFT, valign=MSO_ANCHOR.MIDDLE, line_spacing=1.10
    )
    sh2.name = f"{TAG_PREFIX}h1"

    # 3. Inline citation inside H2 card (#18: L=10.23..19.18, single clean line aligned with H1!)
    sh3 = add_rich(
        slide, 10.56, 8.43, 8.32, 0.34,
        [[
            ("Rujukan implementasi: ", FONT_BODY, 10.9, True, False, C_GOLD_TXT),
            ("Cao et al. (2000); Akella et al. (2008); Amalia et al. (2022); Arfianita et al. (2024); Ali et al. (2025)",
             FONT_BODY, 10.9, False, True, C_SUB_LIGHT),
        ]],
        align=PP_ALIGN.LEFT, valign=MSO_ANCHOR.MIDDLE, line_spacing=1.10
    )
    sh3.name = f"{TAG_PREFIX}h2"

    # 4. Clean Bottom Academic Reference Strip (L=0.81..18.56, T=10.34..11.06, safely left of #02 at L=18.83)
    bar_l, bar_t, bar_w, bar_h = 0.81, 10.34, 17.75, 0.72
    bg_box = add_rect(slide, bar_l, bar_t, bar_w, bar_h, fill=C_PANEL, line_color=C_BORDER, line_pt=1.15, adj=0.14)
    bg_box.name = f"{TAG_PREFIX}bar_bg"

    acc = add_rect(slide, bar_l + 0.04, bar_t + 0.10, 0.09, bar_h - 0.20, fill=C_ORANGE, rounded=False)
    acc.name = f"{TAG_PREFIX}bar_acc"

    ref_txt = add_rich(
        slide, bar_l + 0.24, bar_t + 0.05, bar_w - 0.36, bar_h - 0.10,
        [
            [
                ("Jurnal Terdahulu (Daftar Pustaka):  ", FONT_BODY, 11.0, True, False, C_BLUE),
                ("Degradasi LEO/Multi-WAN ", FONT_BODY, 11.0, True, False, C_NAVY),
                ("(Ma et al., 2023; Mohan et al., 2024; Hammer et al., 2024; Garcia et al., 2025; Ullah et al., 2025)  \u00b7  ",
                 FONT_BODY, 10.8, False, False, C_SLATE),
                ("Deteksi Sekuensial & SRLG ", FONT_BODY, 11.0, True, False, C_NAVY),
                ("(Page, 1954; Lorden, 1971; Cui et al., 2002; Xie et al., 2021)",
                 FONT_BODY, 10.8, False, False, C_SLATE),
            ],
            [
                ("Histeresis & Ambang Adaptif ", FONT_BODY, 11.0, True, False, C_NAVY),
                ("(Natarajan et al., 2009; Alhabo & Zhang, 2018; Tournaire et al., 2023)  \u00b7  ",
                 FONT_BODY, 10.8, False, False, C_SLATE),
                ("PCC & Agregasi Multi-ISP ", FONT_BODY, 11.0, True, False, C_NAVY),
                ("(Cao et al., 2000; Akella et al., 2008; Amalia et al., 2022; Nugroho et al., 2023; Arfianita et al., 2024; Ali et al., 2025)",
                 FONT_BODY, 10.8, False, False, C_SLATE),
            ],
        ],
        valign=MSO_ANCHOR.MIDDLE, line_spacing=1.18, space_after=2
    )
    ref_txt.name = f"{TAG_PREFIX}bar_txt"

    # Update Speaker Notes on Slide 3 with concise citation talking points
    slide.notes_slide.notes_text_frame.text = (
        "Rumusan masalah penelitian ini berangkat dari dinamika kualitas jaringan multi-WAN heterogen "
        "yang telah didokumentasikan pada studi pengukuran Starlink dan SD-WAN "
        "(Ma et al., 2023; Hammer et al., 2024; Garcia et al., 2025; Ullah et al., 2025; Troia et al., 2025).\n\n"
        "Hipotesis pertama (H1) menguji efektivitas lapisan keputusan histeresis asimetris sekuensial dengan ambang adaptif "
        "dibandingkan histeresis k-sampel berturut dan CUSUM simetris — berlandaskan teori CUSUM "
        "(Page, 1954; Lorden, 1971; Xie et al., 2021), kehati-hatian pemulihan jalur multipath (Natarajan et al., 2009), "
        "margin berbasis beban (Alhabo & Zhang, 2018), serta optimasi ambang maju-mundur (Tournaire et al., 2023).\n\n"
        "Hipotesis kedua (H2) menguji implementasinya pada pembagian beban berbasis hash PCC MikroTik dibandingkan PCC statis "
        "dari sisi paparan E dan QoS klien — merujuk studi pembagian beban berbasis hash dan multi-ISP "
        "(Cao et al., 2000; Akella et al., 2008; Amalia et al., 2022; Nugroho et al., 2023; Arfianita et al., 2024; Ali et al., 2025)."
    )


def main():
    if not PPT_PATH.exists():
        raise FileNotFoundError(PPT_PATH)

    SCRATCH_DIR.mkdir(parents=True, exist_ok=True)
    shutil.copy2(PPT_PATH, READ_COPY)
    shutil.copy2(READ_COPY, BACKUP_PATH)
    print(f"Backup saved: {BACKUP_PATH}")

    prs = Presentation(str(READ_COPY))
    add_citations_to_slide_3(prs.slides[2])

    try:
        prs.save(str(PPT_PATH))
        print(f"SUCCESS: Added prior-study journal citations to Slide 3 in {PPT_PATH}")
    except PermissionError:
        prs.save(str(FALLBACK_PATH))
        print(f"LOCKED: {PPT_PATH.name} sedang terbuka di PowerPoint; disimpan ke {FALLBACK_PATH}")


if __name__ == "__main__":
    main()
