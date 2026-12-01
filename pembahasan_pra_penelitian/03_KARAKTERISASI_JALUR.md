# 03. Karakterisasi Jalur — Apa yang Dikatakan Data

> **Sumber:** `Kolektor_Baseline/report_20261119_140603.json` (gabungan 9 file,
> 13–18 Nov 2026) · **Peta ke proposal:** 1.2.1 (QoS), 1.2.2 (FO vs LEO),
> 1.2.9 (SRLG)

## 1. Probe per jalur × target (n ≈ 32.020 per pasang)

| Interface | Target | Loss | RTT median | p95 | maks | Jitter | ACF lag 15 s |
|---|---|---:|---:|---:|---:|---:|---:|
| ether1-ISP-A | 1.1.1.1 | 0,334% | 46,73 ms | 62,36 | 265,95 | 5,89 | 0,721 |
| ether1-ISP-A | 8.8.8.8 | 0,287% | 59,34 ms | 74,78 | 186,80 | 5,82 | 0,299 |
| ether2-ISP-B | 1.1.1.1 | 0,272% | 46,27 ms | 62,47 | 159,55 | 6,12 | 0,733 |
| ether2-ISP-B | 8.8.8.8 | 0,350% | 59,76 ms | 76,53 | 170,94 | 6,16 | 0,506 |
| ether3-ISP-C | 1.1.1.1 | 0,434% | 46,64 ms | 47,45 | **617,62** | **0,37** | **0,957** |
| ether3-ISP-C | 8.8.8.8 | 0,434% | 45,83 ms | 46,43 | 161,41 | **0,27** | 0,325 |

**Baca:**

1. **Dua jalur dinamis vs satu jalur kaku.** ether1/ether2: jitter ±6 ms, p95
   13–17 ms di atas median, episode pendek sering. ether3: jitter 0,3 ms,
   p95 ≈ median (jalur nyaris datar) dengan **satu lonjakan ekstrem 617 ms** —
   pola khas kabel dengan gangguan sesaat.
2. **Loss rata-rata kecil (<0,5%)** namun episode (§3) banyak → degradasi
   berbentuk **burst pendek**, bukan degradation berlarut. Ini alasan mengapa
   aturan "k sampel buruk berturut" mudah meleset dan mengapa ambang harus
   diturunkan dari biaya, bukan hitungan.
3. **ACF lag 15 s = 0,72–0,96** — sampel tidak independen (rekonfigurasi
   satelit periodik 15 detik). Konsekuensi: asumsi i.i.d. klasik pada CUSUM
   lemah → rekomendasi telaah R3 (window-limited CUSUM / AR-CuSum) bukan opsi
   kemewahan.

## 2. Korelasi antarjalur (Pearson atas RTT)

| Pasangan | r (1.1.1.1) | r (8.8.8.8) |
|---|---:|---:|
| ether1 × ether2 | **0,740** | **0,522** |
| ether1 × ether3 | 0,016 | −0,142 |
| ether2 × ether3 | −0,015 | 0,052 |

**Baca:** satu pasangan berkorelasi kuat, pasangan yang melibatkan ether3
nyaris nol. Ini **bukti empiris SRLG**: dua jalur berbagi penyebab degradasi
(cuaca/konstelasi sama), satu jalur independen → evakuasi dari pasangan
berkorelasi wajib diarahkan ke jalur independen (aturan peta aksi: Starlink →
FO). Angka ini selaras dengan kutipan proposal (0,70–0,78 pada rekaman 13 Nov).

## 3. Episode degradasi

| Interface | n episode (1.1.1.1 / 8.8.8.8) | total durasi | median durasi |
|---|---:|---:|---:|
| ether1-ISP-A | 154 / 172 | 1.375 / 1.614 s | 2,6 / 2,7 s |
| ether2-ISP-B | 143 / 220 | 1.490 / 1.986 s | 2,8 / 2,9 s |
| ether3-ISP-C | 20 / 18 | 1.218 / 1.158 s | **10,3 / 7,4 s** |

**Baca:** jalur dinamis → episode **detik** (median ≈ 3 s, ratusan per minggu);
jalur stabil → episode jarang tapi lebih panjang. Dengan siklus Δt = 6 s,
sebuah episode 3 detik mungkin hanya 1 siklus → deteksi harus mengakumulasi
bukti lintas siklus (CUSUM), bukan bereaksi per siklus (akan menjadi alarm
palsu massal) ataupun per hitungan tetap (akan terlambat).

Definisi episode di sini = **operasional** (RTT/loss melewati ambang
`analyze_baseline`), tanpa label insiden nyata — sama seperti definisi episode
di mesin replay (batasan, lihat `06_TEMUAN_IMPLIKASI_BATASAN.md`).

## 4. Throughput (counter interface, rx mean)

| Interface | rx mean | rx p95 | tx mean |
|---|---:|---:|---:|
| ether1-ISP-A | 16,32 Mbps | 26,57 | 1,70 |
| ether2-ISP-B | 15,20 Mbps | 26,35 | 1,85 |
| ether3-ISP-C | **21,38 Mbps** | **51,81** | 1,72 |

Bobot pangsa byte yang dipakai replay E/U (ternormalisasi ke jalur): ether1
0,3216 · ether2 0,3004 · ether3 0,3780.

## 5. Item terbuka #1 — pemetaan interface → jalur fisik

Data menyebut `ether1-ISP-A / ether2-ISP-B / ether3-ISP-C`; dokumen topologi
menyebut `WAN1 = FO, WAN2 = Starlink A, WAN3 = Starlink B`. Korelasi §2
menunjukkan **pasangan ether1×ether2** yang berkorelasi — selaras dengan
"dua Starlink berbagi SRLG". Namun **nama interface ≠ nama jalur** belum
tercatat eksplisit di record mana pun.

Tindakan: sebelum peta aksi SRLG dikunci dan sebelum angka E/U per jalur
dikutip sebagai "FO" atau "Starlink", konfirmasi fisik di lapangan:

```powershell
# urutan port & nama interface (read-only)
Kolektor_Baseline\.venv\Scripts\python.exe Kolektor_Baseline\collector.py --once --no-probe
# lalu cocokkan kind=interface (name, tx/rx) dengan kabel ONT vs terminal Starlink
```

## Cek pemahaman

1. Mengapa p95 ether3 ≈ median tetapi maksimumnya 617 ms — apa artinya bagi
   desain ambang?
2. Korelasi 0,740 vs ≈0 — bagaimana angka ini membenarkan aturan peta aksi
   "Starlink → FO, bukan Starlink lain"?
3. Median episode 3 detik dengan siklus 6 detik — dampaknya ke pilihan k pada
   kebijakan B dan ke kebutuhan CUSUM?