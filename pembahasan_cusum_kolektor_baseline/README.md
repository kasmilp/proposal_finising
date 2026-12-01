# Pembahasan Pengolahan Data CUSUM Dua Arah pada Kolektor Baseline

Folder ini membahas **lengkap bagaimana data mentah `Kolektor_Baseline/` diolah
menjadi keputusan CUSUM dua arah dan metrik E/U/F** — dari schema JSONL keluaran
`collector.py`, binerisasi, kalibrasi LLR, ambang asimetris, sampai evaluasi
empat kebijakan pada siklus yang sama (replay).

Semua angka dalam pembahasan diambil dari **hasil run nyata** pada file data di
repo (bukan contoh karangan), dan dapat direproduksi dengan perintah di bawah.

---

## Pipeline (satu siklus Δt = 6 detik)

```
JSONL kolektor (probe 2 s · interface 10 s)
   │  streaming, kind=probe + kind=interface
   ▼
Binerisasi per sampel — buruk = hilang paket ATAU RTT > median bergulir + 30 ms
   │  median jendela 900 s per (interface, target)
   ▼
Agregasi siklus — pola y dari M = 2 target → hitung b = jumlah target buruk
   │
   ▼
Model observasi — q0 (jendela kalibrasi) & q1 (siklus berat) → LLR ℓ(b)
   │
   ▼
CUSUM dua arah — S↓ akumulasi bukti degradasi (ambang h↓),
   │              S↑ akumulasi bukti pemulihan (ambang h↑ = 4 × h↓)
   ▼
Transisi SEHAT ⇄ DIEVAKUASI → pemetaan kebijakan → E, U, F, tunda, alarm palsu
```

## Berkas

| Berkas | Isi |
|---|---|
| `01_SKEMA_INPUT.md` | Record apa dari JSONL yang dipakai, interval, field, ukuran file |
| `02_PRAPROSES_BINER.md` | Median bergulir, aturan buruk, agregasi siklus, penanda berat |
| `03_KALIBRASI_LLR.md` | Estimasi q0/q1, formula ℓ(b), angka nyata per jalur |
| `04_CUSUM_DUA_ARAH.md` | Barisan S↓/S↑, reset, sapuan ARL, contoh jendela transisi nyata |
| `05_METRIK_E_U_F.md` | Definisi operasional E/U/F/tunda/alarm + tabel hasil 4 kebijakan |
| `06_VALIDASI_DAN_JEBAKAN.md` | Replay determinisme, i.i.d., sensitivitas kalibrasi, batasan |
| `07_PROVENANSI_GAMBAR.md` | Analisis asal-usul gambar "Probe → CUSUM → 3 aturan": bukti dari file mana + uji reproduksi angka 44/20/2 |
| `cusum_dua_arah.py` | Mesin pengolah penuh (stdlib only, tanpa pandas/numpy) |
| `replika_gambar_probe_cusum.py` | Replika visual 3 panel gambar dari data asli (`--tabel file\|bersih`) |
| `eksperimen_akumulasi.py` | Grid reproduksi klaim gambar: tingkat akumulasi × tabel LLR × aturan k |
| `gambar_replika_kalibrasi_file.png` | Replika dengan kalibrasi mesin (puncak S↓ ≈ 16, tidak tembus 24,5) |
| `gambar_replika_kalibrasi_bersih.png` | Replika dengan kalibrasi jendela bersih — mirip gambar asli |
| `hasil/` | CSV per-siklus + JSON ringkasan dari run nyata |

## Reproduksi

```bash
# run kanonik (19,89 jam data, hasil yang dikutip di seluruh dokumen)
python pembahasan_cusum_kolektor_baseline/cusum_dua_arah.py \
  --data Kolektor_Baseline/data/baseline_rb1100ahx4_20261117_181759.jsonl \
  --calib 1500 --target-arl 720

# data kecil (2,21 jam) untuk uji cepat
python pembahasan_cusum_kolektor_baseline/cusum_dua_arah.py \
  --data Kolektor_Baseline/data/baseline_rb1100ahx4_20261113_050431.jsonl \
  --calib 300

# seluruh folder data sekaligus (gabungan)
python pembahasan_cusum_kolektor_baseline/cusum_dua_arah.py \
  --data Kolektor_Baseline/data --calib 1500 --target-arl 720
```

Parameter penting:

| Argumen | Default | Makna |
|---|---:|---|
| `--cycle` | 6 | Δt siklus; 6 s = 3× `probe_interval` (2 s) agar tiap target punya ≥3 sampel |
| `--rtt-margin` | 30 ms | margin di atas median bergulir → sampel buruk (proposal 1.2.1) |
| `--heavy-rtt-margin` | 100 ms | penanda degradasi berat untuk estimasi q1 |
| `--calib` | 600 | siklus awal untuk q0 **dan** sapuan ARL |
| `--target-arl` | 1440 | ARL alarm palsu yang dituju (siklus) — harus terukur di dalam jendela `--calib` |
| `--asym` | 4 | rasio h↑/h↓ (studi pendahuluan 13 Nov: h↑ = 4 × h↓ menurunkan E ke 0,26%) |
| `--k` | 3 | k kebijakan B (k-sampel berturut) |
| `--llr-mode` | `pola` | `pola` = ℓ per b (0..M); `dua` = ℓ(11)/ℓ(lainnya) sesuai proposal |

## Hasil run kanonik (dikutip di 03–06)

Data: `baseline_rb1100ahx4_20261117_181759.jsonl` · 174.352 probe ·
35.165 siklus · 19,89 jam · 3 jalur (M = 2 target: `1.1.1.1`, `8.8.8.8`).

| Kebijakan | E | U | F/jam | Transisi | Alarm palsu | Tunda |
|---|---:|---:|---:|---:|---:|---:|
| A — PCC statis | 0,01709 | 0 | 0 | 0 | 0 | — |
| B — k-sampel (k=3) | 0,01247 | 0,00238 | 2,11 | 42 | 0 | 12,0 s |
| C — CUSUM simetris | 0,01247 | 0,00690 | 1,56 | 31 | 6 | 10,8 s |
| **D — CUSUM asimetris (usulan)** | **0,01189** | 0,02874 | **1,56** | 31 | 6 | 10,8 s |

## Relasi ke proposal

| Bagian folder | Subbab proposal |
|---|---|
| 01–02 (input & biner) | 1.2.1 QoS · 2.4 perangkat · 2.5 perancangan |
| 03 (LLR) | 1.2.7 CUSUM · tabel 6 proposal |
| 04 (dua arah + ambang) | 1.2.6 QCD · 1.2.8 histeresis · 1.2.9 biaya komitmen · 1.2.10 integrasi |
| 05 (metrik) | 06 metrik evaluasi · 2.7 analisis data |
| 06 (validasi) | 2.7.3 uji hipotesis · rekomendasi R1/R2/R3/R7 |

## Cek pemahaman

1. Mengapa median RTT dipakai bergulir, bukan rata-rata seluruh file?
2. Apa beda aturan "buruk" (margin 30 ms) dengan penanda "berat" (margin 100 ms)?
3. Mengapa h↓ dipilih dari sapuan ARL, bukan ditetapkan sembarang angka?
4. Mengapa kebijakan D memiliki U lebih besar daripada C pada F yang sama?
5. Apa arti `ARL=None` pada ringkasan dan mengapa itu tetap lolos sapuan?