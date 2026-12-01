# 02. Data Baseline — Inventaris dan Strategi Pemuatan

> **Sumber:** `Kolektor_Baseline/data/*.jsonl` · **Peta ke proposal:** 2.4 (data),
> 2.6.1 (sumber data)

## 1. Inventaris (per 1 Desember 2026, ± 21.15 WITA)

**20 file · 550 MB · rentang rekaman 13 Nov – 1 Des 2026.**

> **Angka ini hidup:** setiap sesi `collector.py` yang berjalan menambah satu
> file JSONL (mis. `…20261201_211733.jsonl` muncul saat sesi kolektor aktif).
> Angka 20/550 MB adalah inventaris **saat laporan ditulis**; `cek_angka.py`
> memeriksa dengan **batas bawah** (≥20 / ≥500 MB), bukan nilai tetap.

| File (prefix `baseline_`) | MB | Catatan |
|---|---:|---|
| `rb1100ahx4_20261117_181759` | **143,5** | terpanjang → run replay kanonik (05) |
| `rb1100ahx4_20261126_003135` | 78,0 | malam panjang |
| `rb1100ahx4_20261126_190601` | 62,6 | malam |
| `rb1100ahx4_20261125_002823` | 57,7 | malam |
| `rb1100ahx4_20261201_052738` | 57,6 | terbaru (1 Des) |
| `rb1100ahx4_20261130_185345` | 49,8 | 7,11 jam |
| `rb1100ahx4_20261127_043559` | 48,5 | — |
| `rb1100ahx4_20261125_175422` | 30,3 | — |
| `rb1100ahx4_20261113_050431` | 15,6 | **studi pendahuluan 13 Nov** (04) |
| `rb1100ahx4_20261127_132505` | 5,3 | — |
| 10 file < 1 MB (`…071728`, `…162339`, `…175044`, `…224217`, `…052540`, `router_…` ×5) | ≈ 1,2 | uji cepat `--once` |

Jam dalam nama file = **waktu lokal (WITA)**; `ts_utc` di dalamnya = UTC
(konversi +8) — inilah dasar penyebutan "rekaman 13 Nov 05:04 WITA" di proposal
dan pada pembahasan provenansi figure.

## 2. Laporan analisis turunan

Enam file `report_*.json` dihasilkan `analyze_baseline.py`. Yang dipakai sebagai
agregat: **`report_20261119_140603.json`**:

- `records`: **211.716** baris
- `time_range`: 13 Nov 04:43 – 18 Nov 14:11 (gabungan **9 file** rekaman)
- isi: `probe_summary` (6), `correlations` (6), `episodes` (6), `throughput` (18),
  `counts` snapshot (route 18, mangle 23, service 73, …)

Angka lengkap dari laporan ini → `03_KARAKTERISASI_JALUR.md`.

## 3. Strategi pemuatan (mengapa streaming)

| Pendekatan | Biaya |
|---|---|
| `analyze_baseline.py`: `load_records()` memuat seluruh file ke list | file 143 MB ≈ 500 MB RAM |
| mesin CUSUM (`cusum_dua_arah.py`): **parser per baris**, hanya menyimpan probe + ujung counter interface | ≈ 35 ribu siklus pada run kanonik — ringan |

Aturan praktis di repo:

- satu file ≤ 30 MB → boleh `load_records` untuk analisis cepat;
- gabungan seluruh folder → **wajib** streaming (mode `--data folder`);
- keluaran analisis disimpan di `hasil/` (CSV per-siklus + JSON ringkasan),
  bukan dimodifikasi dari data mentah (data mentah = immutable).

## 4. Integritas data

- File di-ignore Git (`data/`, `logs/`) — sumber kebenaran = salinan lokal +
  arsip `proposal_loadbalancing` (9 file lama tercatat di `report_…140603.json`
  lewat path arsip).
- Counter `rx-byte/tx-byte` bisa **reset saat reboot** → pembobotan E/U
  otomatis membuang delta negatif (dijelaskan di `05_REPLAY_CUSUM.md`).
- Rekaman berhenti-tengah (router/offline) meninggalkan celah waktu → siklus
  tak terbentuk; analisis wajib memperlakukan celah sebagai batas segmen.

## Cek pemahaman

1. Mengapa nama file tidak boleh dijadikan satu-satunya sumber waktu?
2. Berapa perkiraan RAM bila seluruh folder (550 MB) dimuat sekaligus dengan
   `load_records`? Solusinya apa?
3. File kecil < 1 MB — untuk apa, dan apakah layak masuk analisis agregat?