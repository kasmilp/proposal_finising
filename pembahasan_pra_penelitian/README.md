# Pembahasan Pra Penelitian

Folder ini = **pembahasan per bagian** dari laporan ringkas `PRA_PENELITIAN.md`
(berada di folder ini). Bedanya: laporan = satu file padat untuk dikumpulkan;
folder ini = uraian per topik dengan bacaan, jebakan, dan cara memeriksanya.

Semua angka dikutip dari data nyata di repo dan **dapat diverifikasi ulang**
dengan satu perintah (`cek_angka.py`, lihat §Reproduksi).

## Peta folder

| Berkas | Bahasan |
|---|---|
| `01_KONFIGURASI_DAN_PENGUKURAN.md` | Lokasi, topologi 3 WAN, kolektor read-only, interval & record JSONL, keamanan |
| `02_DATA_BASELINE.md` | Inventaris 20 file (550 MB, 13 Nov–1 Des), file utama, strategi pemuatan streaming |
| `03_KARAKTERISASI_JALUR.md` | Tabel probe 6 baris, korelasi antarjalur (SRLG), episode, throughput, ACF 15 s, item terbuka pemetaan interface |
| `04_STUDI_PENDAHULUAN.md` | Angka rekaman 13 Nov (6,52% → 0,26%), U 4,6→17,8%, 76% siklus buruk dari FO, provenansi Gambar 10/11 |
| `05_REPLAY_CUSUM.md` | Run kanonik 19,89 jam: parameter, tabel E/U/F 4 kebijakan, ambang & q₀ per jalur, determinisme, jebakan kalibrasi |
| `06_TEMUAN_IMPLIKASI_BATASAN.md` | 7 temuan kunci, implikasi desain penelitian utama, 4 item terbuka, batasan yang melekat |
| `cek_angka.py` | Verifikasi: inventaris · angka report · metrik replay — mencetak PASS/FAIL per butir |
| `PRA_PENELITIAN.md` | laporan ringkas satu file (kumpulan § 01–06) |
| `pengujian_sementara/` | **Program pengujian sementara** (smoke test berjenjang) + laporan hasil di `hasil_uji/` |

## Angka kunci (ringkas)

> Angka inventaris **hidup** — kolektor yang berjalan menambah file; verifikasi
> memakai batas bawah (≥), bukan nilai tetap (lihat `02_DATA_BASELINE.md` §1).

- **Data:** 20 file JSONL · 550 MB · 13 Nov 2026 – 1 Des 2026 · probe 2 detik × 3 interface × 2 target.
- **Karakterisasi (gabungan 13–18 Nov, n ≈ 32.020/pasang):** loss 0,27–0,43%; jitter jalur dinamis ±6 ms vs jalur stabil 0,3 ms; **korelasi ether1×ether2 = 0,740 / 0,522**, pasangan ether3 ≈ 0.
- **Replay kanonik (file 17 Nov):** 19,89 jam · 174.352 probe · 35.165 siklus — A: E 0,01709 · B: 0,01247/F 2,11 · C: 0,01247/F 1,56 · **D: 0,01189/F 1,56, U 0,02874**.
- **Studi pendahuluan 13 Nov:** E 6,52% → 5,94% → 2,39% → **0,26%** (asimetris 4×); U 4,6% (rasio 4) → 17,8% (rasio 8).

## Reproduksi

```powershell
# verifikasi seluruh angka yang dikutip di folder ini
python pembahasan_pra_penelitian\cek_angka.py

# pengujian sementara (smoke test berjenjang, termasuk uji pipeline & figure)
python pembahasan_pra_penelitian\pengujian_sementara\uji_singkat.py
python pembahasan_pra_penelitian\pengujian_sementara\uji_singkat.py --koneksi  # + uji koneksi kolektor

# ulangi analisis karakterisasi (§03)
python Kolektor_Baseline\analyze_baseline.py --data-dir Kolektor_Baseline\data

# ulangi replay CUSUM (§05)
python pembahasan_cusum_kolektor_baseline\cusum_dua_arah.py `
  --data Kolektor_Baseline\data\baseline_rb1100ahx4_20261117_181759.jsonl `
  --calib 1500 --target-arl 720

# kumpulkan data baru (read-only)
Kolektor_Baseline\.venv\Scripts\python.exe Kolektor_Baseline\collector.py --once
```

## Relasi ke berkas lain

| Berkas | Peran |
|---|---|
| `PRA_PENELITIAN.md` | laporan ringkas satu file (kumpulan § ini) |
| `pengujian_sementara/` | program pengujian sementara + laporan `hasil_uji/` |
| `../Kolektor_Baseline/` | data mentah + kolektor + analyzer |
| `../pembahasan_cusum_kolektor_baseline/` | mesin replay CUSUM + pembahasan metrik & provenansi figure |
| `../review_jurnal_2023_2026/` | telaah 50 paper → celah G1–G8 yang membingkai temuan |
| `../Proposal_krm_shr_mekanisme_baru.docx` | proposal; angka §04 dikutip di subbab 1.1 |