# -*- coding: utf-8 -*-
"""1) Cleanly revert the temporary citations added to Slide 3 (restoring Slide 3 to its
   original state).
2) Add verified prior-study journal citations from proposal_baru.docx (Daftar Pustaka
   & Lampiran 1 Tabel 10) directly onto Slide 5 (RESEARCH GAP & NOVELTY), mapped 1-to-1
   under each Research Gap item and each Novelty pillar.

Idempotent: removes only shapes named with prefix 'REF_S3_' (Slide 3) and 'REF_S5_' (Slide 5).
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
    C_GOLD_TXT,
    C_NAVY,
    C_SLATE,
    C_SUB_LIGHT,
    FONT_BODY,
    add_rect,
    add_rich,
)

PPT_PATH = BASE_DIR / "kasmil_papalia_proposal.pptx"
FALLBACK_PATH = BASE_DIR / "kasmil_papalia_proposal_slide5_ref.pptx"
SCRATCH_DIR = pathlib.Path(
    r"C:\Users\kasmi\.gemini\antigravity\brain\77f85ab4-cd56-4289-b29a-8710bd848853\scratch"
)
READ_COPY = SCRATCH_DIR / "kasmil_read_s5_ref.pptx"
BACKUP_PATH = SCRATCH_DIR / "kasmil_pre_slide5_ref_backup.pptx"


def clean_slide_3(slide):
    removed = 0
    for sh in list(slide.shapes):
        if sh.name.startswith("REF_S3_"):
            el = sh._element
            el.getparent().remove(el)
            removed += 1
        elif sh.has_text_frame:
            txt = sh.text_frame.text.strip()
            if txt.startswith("Metode usulan mampu"):
                sh.top = Inches(6.30)
            elif txt.startswith("Penerapan metode usulan pada PCC"):
                sh.top = Inches(6.29)
    if slide.has_notes_slide:
        slide.notes_slide.notes_text_frame.text = ""
    print(f"Reverted Slide 3 cleanly (removed {removed} REF_S3 shapes).")


def add_citations_to_slide_5(slide):
    for sh in list(slide.shapes):
        if sh.name.startswith("REF_S5_"):
            el = sh._element
            el.getparent().remove(el)

    # ------------------------------------------------------------------
    # LEFT CARD: RESEARCH GAP (L=0.82..9.06, text inner L=1.17, W=7.42)
    # ------------------------------------------------------------------
    left_refs = [
        ("gap1", 5.96, "Terdahulu: ",
         "Cao et al. (2000); Amalia et al. (2022); Nugroho et al. (2023); Arfianita et al. (2024)"),
        ("gap2", 7.31, "Terdahulu: ",
         "Wang & Kuo (2013); Juan et al. (2022); Putra (2024); Troia et al. (2025)"),
        ("gap3", 8.66, "Terdahulu: ",
         "Wang et al. (2002); Tartakovsky et al. (2006); Xie et al. (2021)"),
    ]
    for key, top_y, lbl, cites in left_refs:
        sh = add_rich(
            slide, 1.17, top_y, 7.55, 0.36,
            [[
                (lbl, FONT_BODY, 11.4, True, False, C_BLUE),
                (cites, FONT_BODY, 11.4, False, True, C_SLATE),
            ]],
            align=PP_ALIGN.LEFT, valign=MSO_ANCHOR.MIDDLE
        )
        sh.name = f"REF_S5_{key}"

    # Bottom Gap Summary Pill inside Left Card (T=9.14..9.66)
    pill = add_rect(
        slide, 1.17, 9.14, 7.54, 0.50,
        fill=C_BLUE_SOFT, line_color=C_BLUE_LINE, line_pt=1.0, adj=0.18
    )
    pill.name = "REF_S5_gap_pill"
    ptxt = add_rich(
        slide, 1.30, 9.17, 7.28, 0.44,
        [[
            ("Celah (Tabel 10): ", FONT_BODY, 11.2, True, False, C_BLUE),
            ("belum ada penurunan ambang asimetris adaptif dari komitmen per-koneksi & headroom.",
             FONT_BODY, 11.2, False, False, C_NAVY),
        ]],
        align=PP_ALIGN.LEFT, valign=MSO_ANCHOR.MIDDLE
    )
    ptxt.name = "REF_S5_gap_pill_txt"

    # ------------------------------------------------------------------
    # RIGHT CARD: NOVELTY YANG DIUSULKAN (L=10.37..19.18, inner L=10.73, W=8.05)
    # ------------------------------------------------------------------
    right_refs = [
        ("nov1", 5.96, "Landasan: ",
         "Page (1954); Lorden (1971); Moustakides (1986); Xie et al. (2021)"),
        ("nov2", 7.33, "Landasan: ",
         "Natarajan et al. (2009); Stevens-Navarro et al. (2008); Tournaire et al. (2023)"),
        ("nov3", 9.16, "Konteks beban, SRLG & multi-ISP: ",
         "Little (1961); Cui et al. (2002); Alhabo & Zhang (2018); Ali et al. (2025)"),
    ]
    for key, top_y, lbl, cites in right_refs:
        h_box = 0.48 if key == "nov3" else 0.36
        sh = add_rich(
            slide, 10.73, top_y, 8.10, h_box,
            [[
                (lbl, FONT_BODY, 11.4, True, False, C_GOLD_TXT),
                (cites, FONT_BODY, 11.4, False, True, C_SUB_LIGHT),
            ]],
            align=PP_ALIGN.LEFT, valign=MSO_ANCHOR.MIDDLE, line_spacing=1.14
        )
        sh.name = f"REF_S5_{key}"

    # Speaker Notes on Slide 5 explaining the exact prior literature mapping
    slide.notes_slide.notes_text_frame.text = (
        "Slide ini memetakan celah penelitian terdahulu (kiri) terhadap kebaruan yang diusulkan (kanan), "
        "selaras dengan matriks tinjauan pustaka pada Lampiran 1 (Tabel 10) proposal.\n\n"
        "Pada sisi Research Gap: (1) Pembagian beban berbasis hash statis seperti Cao et al. (2000), Amalia et al. (2022), "
        "Nugroho et al. (2023), dan Arfianita et al. (2024) menjaga konsistensi sesi tetapi tidak adaptif terhadap degradasi jalur; "
        "(2) Pendekatan skoring sesaat, failover threshold, dan timer tetap seperti Wang & Kuo (2013), Juan et al. (2022), "
        "Putra (2024), dan survei SD-WAN Troia et al. (2025) umumnya heuristik dan tidak diturunkan dari konsekuensi keputusan; "
        "(3) Penerapan CUSUM jaringan seperti Wang et al. (2002), Tartakovsky et al. (2006), dan tinjauan Xie et al. (2021) "
        "memakai ambang simetris untuk kedua arah.\n\n"
        "Pada sisi Novelty: kami menggabungkan landasan CUSUM dua arah (Page, 1954; Lorden, 1971; Moustakides, 1986), "
        "gagasan asimetri pemulihan jalur dan ambang maju-mundur (Natarajan et al., 2009; Stevens-Navarro et al., 2008; "
        "Tournaire et al., 2023), serta konteks umur koneksi (Little, 1961), SRLG (Cui et al., 2002), margin berbasis beban "
        "(Alhabo & Zhang, 2018), dan agregasi multi-ISP (Ali et al., 2025) untuk menurunkan ambang asimetris adaptif berbasis "
        "komitmen per-koneksi dan headroom kapasitas."
    )


def main():
    if not PPT_PATH.exists():
        raise FileNotFoundError(PPT_PATH)

    SCRATCH_DIR.mkdir(parents=True, exist_ok=True)
    shutil.copy2(PPT_PATH, READ_COPY)
    shutil.copy2(READ_COPY, BACKUP_PATH)
    print(f"Backup saved: {BACKUP_PATH}")

    prs = Presentation(str(READ_COPY))
    clean_slide_3(prs.slides[2])
    add_citations_to_slide_5(prs.slides[4])

    try:
        prs.save(str(PPT_PATH))
        print(f"SUCCESS: Reverted Slide 3 and added prior-study citations to Slide 5 in {PPT_PATH}")
    except PermissionError:
        prs.save(str(FALLBACK_PATH))
        print(f"LOCKED: {PPT_PATH.name} sedang terbuka di PowerPoint; disimpan ke {FALLBACK_PATH}")


if __name__ == "__main__":
    main()
