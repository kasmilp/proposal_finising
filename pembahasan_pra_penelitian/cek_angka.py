#!/usr/bin/env python3
# language: Python 3.11, file: cek_angka.py, runtime: Windows/Linux, stdlib only.
"""
Verifikasi angka yang dikutip di folder pembahasan_pra_penelitian — membandingkan
terhadap sumber nyata (data/, report JSON, hasil replay, docx proposal).

Run:  python pembahasan_pra_penelitian/cek_angka.py
Exit: 0 = semua PASS · 1 = ada FAIL (pesan menyebut kutipan mana yang melenceng)
"""
import glob
import hashlib
import json
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
RESULTS = []


def check(name, got, want):
    ok = got == want
    RESULTS.append((ok, name, got, want))
    print(f"  [{'PASS' if ok else 'FAIL'}] {name}: {got!r}"
          + ("" if ok else f"  (kutipan: {want!r}"))


def check_range(name, got, lo, hi):
    ok = lo <= got <= hi
    RESULTS.append((ok, name, got, f"{lo}..{hi}"))
    print(f"  [{'PASS' if ok else 'FAIL'}] {name}: {got!r}"
          + ("" if ok else f"  (kutipan: {lo}..{hi})"))


# --- §02 inventaris data (angka hidup: kolektor aktif menambah file) ---
print("== 02_DATA_BASELINE ==")
files = sorted(glob.glob(str(ROOT / "Kolektor_Baseline" / "data" / "*.jsonl")))
total = sum(os.path.getsize(f) for f in files)
check_range("jumlah file JSONL (>= saat laporan 1 Des, kolektor aktif)",
            len(files), 20, 100)
check_range("total ukuran MB (>=)", round(total / 1e6, 0), 500, 5000)
check_range("file >= 15 MB (>=)", len([f for f in files
                                       if os.path.getsize(f) >= 15e6]), 9, 50)

# --- §03 karakterisasi (report agregat) ---
print("== 03_KARAKTERISASI_JALUR ==")
rep_path = ROOT / "Kolektor_Baseline" / "report_20261119_140603.json"
rep = json.load(open(rep_path, encoding="utf-8"))
check("records", rep["records"], 211716)
check("time_range.start", rep["time_range"]["start"][:16], "2026-11-13T04:43")
check("time_range.end", rep["time_range"]["end"][:16], "2026-11-18T14:11")
ps = {(p["interface"], p["target"]): p for p in rep["probe_summary"]}
a = ps[("ether1-ISP-A", "1.1.1.1")]
check("ether1/1.1.1.1 loss", a["loss_pct"], 0.334)
check("ether1/1.1.1.1 median", a["rtt_median_ms"], 46.73)
check("ether1/1.1.1.1 jitter", a["jitter_ms"], 5.89)
check("ether1/1.1.1.1 acf15s", a["autocorr_15s"], 0.721)
c = ps[("ether3-ISP-C", "1.1.1.1")]
check("ether3/1.1.1.1 jitter", c["jitter_ms"], 0.37)
check("ether3/1.1.1.1 maks", c["rtt_max_ms"], 617.62)
corr = {(x["interface_a"], x["interface_b"], x["target"]): x["pearson_r"]
        for x in rep["correlations"]}
check("korelasi ether1xether2 (1.1.1.1)", corr[("ether1-ISP-A", "ether2-ISP-B", "1.1.1.1")], 0.74)
check("korelasi ether1xether2 (8.8.8.8)", corr[("ether1-ISP-A", "ether2-ISP-B", "8.8.8.8")], 0.522)
check("korelasi ether1xether3 (1.1.1.1)", corr[("ether1-ISP-A", "ether3-ISP-C", "1.1.1.1")], 0.016)
ep = {(e["interface"], e["target"]): e for e in rep["episodes"]}
check("episode ether1 n (1.1.1.1)", ep[("ether1-ISP-A", "1.1.1.1")]["episodes"], 154)
check("episode ether1 median (1.1.1.1)", ep[("ether1-ISP-A", "1.1.1.1")]["median_duration_s"], 2.6)
th = {t["interface"]: t for t in rep["throughput"]}
check("rx_mean ether3", round(th["ether3-ISP-C"]["rx_mean_mbps"], 2), 21.38)

# --- §05 replay kanonik ---
print("== 05_REPLAY_CUSUM ==")
HASIL = ROOT / "pembahasan_cusum_kolektor_baseline" / "hasil"
rk = json.load(open(HASIL / "baseline_rb1100ahx4_20261117_181759_ringkasan.json",
                    encoding="utf-8"))
check("durasi_jam", rk["durasi_jam"], 19.89)
check("probe terbaca", rk["probe"]["terbaca"], 174352)
m = rk["metrik_agregat"]
check("A E", m["A"]["E"], 0.01709)
check("B E", m["B"]["E"], 0.01247)
check("B F/jam", m["B"]["F_per_jam"], 2.11)
check("C F/jam", m["C"]["F_per_jam"], 1.56)
check("D E", m["D"]["E"], 0.01189)
check("D U", m["D"]["U"], 0.02874)
check("bobot ether1", rk["bobot_byte"]["ether1-ISP-A"], 0.3216)
check("bobot ether3", rk["bobot_byte"]["ether3-ISP-C"], 0.378)
ant = rk["antarmuka"]
check("ether1 h_down/h_up",
      (ant["ether1-ISP-A"]["ambang"]["h_down"],
       ant["ether1-ISP-A"]["ambang"]["h_up"]), (16.5, 66.0))
check("ether2 h_down/h_up",
      (ant["ether2-ISP-B"]["ambang"]["h_down"],
       ant["ether2-ISP-B"]["ambang"]["h_up"]), (10.0, 40.0))
check("ether1 q0", ant["ether1-ISP-A"]["model_observasi"]["q0"], 0.0147)
csv = HASIL / "baseline_rb1100ahx4_20261113_050431_per_siklus.csv"
sha = hashlib.sha256(open(csv, "rb").read()).hexdigest().upper()
check("SHA CSV replay deterministik (file 13 Nov, --calib 300)",
      sha[:16], "363713DEBE67A408")

# --- §04 angka studi pendahuluan di proposal ---
print("== 04_STUDI_PENDAHULUAN (docx proposal) ==")
import docx  # noqa: E402

d = docx.Document(str(ROOT / "Proposal_krm_shr_mekanisme_baru.docx"))
blob = "\n".join(p.text for p in d.paragraphs)
for angka in ("6,52%", "5,94%", "2,39%", "0,26%", "17,8%", "0,70–0,78"):
    check(f"proposal memuat {angka}", angka in blob, True)

# --- laporan ringkas ada (pindah ke folder ini) ---
print("== PRA_PENELITIAN.md ==")
lap = HERE / "PRA_PENELITIAN.md"
check("file laporan ada", lap.is_file(), True)
txt = lap.read_text(encoding="utf-8")
for frasa in ("550 MB", "19,89 jam", "0,01189", "6,52%"):
    check(f"laporan memuat {frasa!r}", frasa in txt, True)

# --- ringkasan ---
fails = [r for r in RESULTS if not r[0]]
print(f"\nTOTAL: {len(RESULTS) - len(fails)} PASS · {len(fails)} FAIL")
if fails:
    for _, name, got, want in fails:
        print(f"  !! {name}: got={got!r} want={want!r}")
    sys.exit(1)