# -*- coding: utf-8 -*-
"""Ekspor semua slide Presentasi_Lengkap_Video_2026.pptx menjadi PNG 1920x1080
menggunakan Microsoft PowerPoint COM automation.
"""
import os
import sys
import time
import win32com.client

BASE = os.path.dirname(os.path.abspath(__file__))
PPTX = os.path.join(BASE, "Presentasi_Lengkap_Video_2026.pptx")
OUT_DIR = os.path.join(BASE, "slides_png")


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    if not os.path.exists(PPTX):
        print(f"ERROR: PPTX not found: {PPTX}", file=sys.stderr)
        sys.exit(1)

    ppt = win32com.client.Dispatch("PowerPoint.Application")
    try:
        # Open headless (WithWindow=False)
        pres = ppt.Presentations.Open(PPTX, ReadOnly=True, Untitled=False, WithWindow=False)
        count = pres.Slides.Count
        print(f"Exporting {count} slides from {PPTX} -> {OUT_DIR}")
        for idx in range(1, count + 1):
            out_path = os.path.join(OUT_DIR, f"slide_{idx:02d}.png")
            pres.Slides(idx).Export(out_path, "PNG", 1920, 1080)
            print(f"  Exported slide_{idx:02d}.png")
        pres.Close()
    finally:
        # Only quit if no other presentations are open
        try:
            if ppt.Presentations.Count == 0:
                ppt.Quit()
        except Exception:
            pass
    print("DONE exporting PNG slides.")


if __name__ == "__main__":
    main()
