# 04. Studi Pendahuluan 13 November — Angka yang Dikutip Proposal

> **Sumber data:** `Kolektor_Baseline/data/baseline_rb1100ahx4_20261113_050431.jsonl`
> (15,6 MB · 132,6 menit · mulai 05:04 WITA) · **Dikutip di:** proposal subbab 1.1
> · **Provenansi figure:** `pembahasan_cusum_kolektor_baseline/07_PROVENANSI_GAMBAR.md`

## 1. Konteks rekaman

Rekaman 13 Nov 05:04 WITA berisi **degradasi nyata** (bukan malam bersih).
Pada rekaman inilah empat kebijakan dibandingkan dengan **porsi beban yang
jatuh ke jalur terbukti buruk dalam 60 detik berikutnya**:

| Kebijakan | Paparan E | Frekuensi F |
|---|---:|---:|
| PCC statis 1:1:1 (konfigurasi eksisting) | **6,52%** | 0 |
| Histeresis k-sampel-berturut | 5,94% | **38 /jam** |
| CUSUM dua arah simetris | 2,39% | 12,8 /jam |
| **CUSUM dua arah asimetris (h↑ = 4 × h↓)** | **0,26%** | **1,6 /jam** |

**Baca:** asimetri 4× menurunkan E **26 kali lipat** sementara frekuensi
rekonfigurasi justru paling rendah (1,6/jam vs 38/jam hitungan tetap).
Hitungan tetap (k-sampel) hampir tak menolong E (6,52 → 5,94%) tetapi
menghasilkan 38 perubahan status per jam — buang-buang tulisan.

## 2. Batas atas asimetri (malam bersih)

Pada malam tanpa degradasi berarti:

| Rasio h↑/h↓ | Kapasitas jalur sehat tertahan (U) |
|---|---:|
| 4× | 4,6% |
| **8×** | **17,8%** |

**Baca:** asimetri bermanfaat, tetapi **besarnya tidak boleh ditebak** — naik
ke 8×, sistem mulai "menyimpan" kapasitas sehat yang seharusnya terpakai.
Inilah dasar argumen proposal bahwa h↑ harus **fungsi headroom H** (biaya
menahan kapasitas membesar saat kapasitas langka) — bukan faktor tetap.

## 3. Dua fakta struktural lain dari rekaman ini

1. **Korelasi dua Starlink 0,70–0,78 pada siklus yang sama** → keduanya bukan
   cadangan independen (SRLG) — konsisten dengan korelasi 0,740 di
   `03_KARAKTERISASI_JALUR.md` §2.
2. **Malam 17 Nov: 76% siklus buruk berasal dari jalur FO** → jalur kabel punya
   episode degradasi sendiri; "FO = selalu sehat" adalah asumsi palsu.

## 4. Skala angka: tiga keluarga — jangan dicampur

| Sumber | k-sampel | CUSUM simetris | CUSUM asimetris |
|---|---:|---:|---:|
| Proposal 1.1 (studi pendahuluan, **per jam**) | 38 | 12,8 | 1,6 |
| Gambar 10 (per 132,6 menit → /jam) | 19,9 | 9,0 | 0,9 |
| Replay kanonik file 17 Nov (05, k=3, h↓ otomatis, **per jam**) | 2,11 | 1,56 | 1,56 |

Ketiganya **file / parameter berbeda**; semua sah untuk konteksnya. Saat
mengutip di sidang: selalu sebutkan **file + parameter** bersamanya.

## 5. Provenansi Gambar 10 & Gambar 11

- **Gambar 10** (kurva pertukaran E–U): titik-titiknya berasal dari sapuan rasio
  pada rekaman ini.
- **Gambar 11** (main flowchart): kontennya = alur 2.5.6; versi angka panel
  (h↓ = 24,5, h↑ = 98, k = 5) berasal dari file ini juga — telah diverifikasi
  metadata (jam mulai 05:04 WITA = 21:04:41 UTC; durasi 132,6 menit = sumbu-x;
  M = 2 target) dengan reproduksi parsial (simetris 20 ✓ eksak, asimetris 2 ✓
  eksak di varian lain, k=44 belum tertangkap varian mana pun → script asli
  tidak ada di repo). Detail penuh + dua PNG replika:
  `pembahasan_cusum_kolektor_baseline/07_PROVENANSI_GAMBAR.md`.

## Cek pemahaman

1. Mengapa 38 perubahan/jam pada k-sampel justru menjadi argumen *melawan*
   hitungan tetap, bukan untuknya?
2. Apa yang membatasi rasio asimetri (4× → 8×) dan dari mana batas itu
   seharusnya diturunkan?
3. Saat angka 19,9/jam dan 38/jam muncul berdampingan — apa yang wajib
   disebut agar tidak dianggap kontradiktif?