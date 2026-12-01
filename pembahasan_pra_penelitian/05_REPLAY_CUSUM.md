# 05. Replay CUSUM Dua Arah — Uji Pra-Penelitian pada Rekaman

> **Mesin:** `pembahasan_cusum_kolektor_baseline/cusum_dua_arah.py` ·
> **Hasil:** `pembahasan_cusum_kolektor_baseline/hasil/*_ringkasan.json` ·
> **Peta ke proposal:** 1.2.10 (integrasi), 2.3.3 (replay), 2.7.3 (uji hipotesis)

## 1. Konfigurasi run kanonik

```
file   : baseline_rb1100ahx4_20261117_181759.jsonl  (143,5 MB)
durasi : 19,89 jam · 174.352 probe · 35.165 siklus (Δt = 6 s)
kalib  : 1.500 siklus awal (q₀ + sapuan ARL) · target ARL 720
aturan : buruk = hilang paket ATAU RTT > median bergulir 900 s + 30 ms
ambang : h↑ = 4 × h↓ (aspek asimetris) · pembanding B: k = 3
bobot  : byte share ternormalisasi — ether1 0,3216 · ether2 0,3004 · ether3 0,3780
```

## 2. Hasil (empat kebijakan pada siklus yang identik)

| Kebijakan | E | U | F/jam | Transisi | Alarm palsu | Tunda |
|---|---:|---:|---:|---:|---:|---:|
| A — PCC statis | 0,01709 | 0 | 0 | 0 | 0 | — |
| B — k-sampel (k=3) | 0,01247 | 0,00238 | 2,11 | 42 | 0 | 12,0 s |
| C — CUSUM simetris | 0,01247 | 0,00690 | 1,56 | 31 | 6 | 10,8 s |
| **D — CUSUM asimetris (usulan)** | **0,01189** | 0,02874 | **1,56** | 31 | 6 | 10,8 s |

Parameter terkalibrasi per jalur:

| Jalur | q₀ | q₁ | h↓ | h↑ | ARL terukur |
|---|---:|---:|---:|---:|---:|
| ether1-ISP-A | 0,0147 | 0,4457 | 16,5 | 66,0 | 0 alarm di jendela (lolos konservatif) |
| ether2-ISP-B | 0,0164 | 0,4766 | 10,0 | 40,0 | 1.075 ≥ 720 ✓ |
| ether3-ISP-C | 0,0013 | 0,9765 | 6,0 | 24,0 | 0 alarm (jalur sangat bersih) |

## 3. Baca hasil

1. **D menang di E pada F setara dengan C** (0,01189 vs 0,01247, F sama 1,56):
   pemulihan yang sabar tidak menambah frekuensi tulis — hanya menunda
   pemulihan semu.
2. **U_D ≈ 4 × U_C** (0,02874 vs 0,00690): harga keputusan konservatif.
   Inilah titik pada **frontier E–U** — makanya proposal menyatakan klaim sebagai
   "E lebih rendah pada U setara" dan mewajibkan sapuan beberapa ambang (R2),
   bukan satu titik.
3. **B paling jujur tetapi paling gelisah:** 0 alarm palsu, tetapi F 2,11/jam
   (35% lebih sering menulis) dan tunda terbesar (12,0 s) — hitungan tetap tidak
   menimbang kuat bukti.
4. **Semua kebijakan mengalahkan A** (E 0,01709) → keputusan adaptif layak.

## 4. Determinisme — terbukti, bukan klaim

Kontrak replay: masukan identik ⇒ perbedaan murni dari aturan keputusan.
Bukti: run ulang **dua kali pada file kecil 13 Nov** (`…050431.jsonl`,
`--calib 300`) menghasilkan **SHA-256 CSV identik**
`363713DEBE67A40816529D4638C817778EEE1D4A01C1046863A69980530B8682`
(mesin tanpa `random`, tanpa panggilan jaringan, waktu berasal dari `ts_utc` —
properti kode, sehingga berlaku pula untuk run kanonik §1).

## 5. Jebakan yang sudah dialami (regression check)

| Jebakan | Gejala | Penanganan |
|---|---|---|
| Indeks transisi tertukar posisi daftar | alarm palsu B = 55 (mustahil — B hanya pindah saat `link_bad`) | indeks siklus dari status; kini B alarm = 0 |
| Bobot menghitung interface LAN | E/U tercampur trafik lokal (bridge hotspot 30%) | bobot hanya antarmuka objek probe, ternormalisasi |
| Sapuan ARL berhenti di h ≤ 12 | h dipilih diam-diam tanpa memenuhi target | rentang 1–60 + `arl_terukur` selalu ditulis |
| `--calib` < `--target-arl` | ARL tak terukur → h kebablasan → E D ≈ A | syarat `calib ≥ 1,5 × target` (kanonik: 1500/720) |

## 6. Batas run ini

- bobot byte **konstan per file**, bukan headroom H(t) per siklus → U belum
  menangkap "kapasitas langka" (butuh counter per interval + kapasitas kontrak);
- episode **operasional** (tanpa label cuaca) → tunda/alarm = pendekatan;
- satu file 19,89 jam → generalisasi lintas musim belum bisa diklaim.

Detail per jalur & tabel lengkap: `pembahasan_cusum_kolektor_baseline/05_METRIK_E_U_F.md`
dan `06_VALIDASI_DAN_JEBAKAN.md`.

## Cek pemahaman

1. Mengapa F kebijakan D sama dengan C sedangkan h↑ berbeda 4×?
2. Apa arti "U_D ≈ 4 × U_C" bagi cara mengklaim hasil di sidang?
3. Syarat apa yang harus dipenuhi `--calib` agar sapuan ARL valid?