# 06. Temuan, Implikasi, dan Batasan

> Merangkum `01`–`05` menjadi keputusan desain untuk penelitian utama.
> **Peta ke proposal:** 1.5 (tujuan), 1.7 (batasan), 2.5 (perancangan), 2.6 (skenario)

## 1. Tujuh temuan kunci

| # | Temuan | Bukti | Bab proposal |
|---|---|---|---|
| 1 | **PCC statis menyimpan 6,52% beban pada jalur yang terbukti buruk** — masalah empiris, bukan asumsi | `04` §1 | 1.1 |
| 2 | **Asimetri 4× menurunkan E 26× tanpa F meledak; 8× borong U (17,8%)** → ambang harus fungsi headroom | `04` §1–2 | 1.1, 1.2.9 |
| 3 | **SRLG nyata:** ether1×ether2 r = 0,740/0,522; pasangan ether3 ≈ 0 | `03` §2 | 1.2.2, 1.2.9 |
| 4 | **Asumsi i.i.d. lemah:** ACF lag 15 s 0,72–0,96 (rekonfigurasi 15 detik) | `03` §1 | 1.2.7 + R3 |
| 5 | **Degradasi berdurasi detik** (median episode 2,6–2,9 s) → hitungan tetap tak cukup, akumulasi bukti dibutuhkan | `03` §3 | 1.2.6–1.2.8 |
| 6 | **Karakteristik jalur beda tajam** (jitter 6 ms vs 0,3 ms) → kalibrasi q₀/q₁ + sapuan ARL **per jalur** | `03` §1, `05` §2 | 2.3.3 |
| 7 | **Replay deterministik terbukti** (SHA identik antar-run) — dasar klaim masukan identik H1/H2 | `05` §4 | 2.7.3 |

## 2. Keputusan desain yang sudah siap

| Aspek | Nilai | Sumber |
|---|---|---|
| Siklus Δt | **6 s** (3 × probe_interval) | `01` §3 |
| Aturan buruk | hilang **atau** RTT > median bergulir 900 s + **30 ms** | `01` §3, proposal 1.2.1 |
| Mode observasi | pola M = 2 bit → ℓ(b), q₀ jendela normal / q₁ siklus berat | mesin replay |
| Ambang | h↓ lewat sapuan ARL per jalur; **h↑ = 4 × h↓** sebagai titik awal | `05` §2 |
| Peta aksi | pasangan berkorelasi → evakuasi ke jalur independen | `03` §2 |
| Kuantisasi | minimal-remap pada N bucket (F rendah) | proposal 2.5.5 |
| Urutan validasi | **replay → mode bayangan → produksi aktif bertahap** (jam sepi dulu) | `05`, proposal 2.3.3 |
| Pembanding | A statis · B k-sampel k=3 · C simetris · D usulan | `05` §2 |

## 3. Empat item terbuka (harus selesai sebelum penelitian utama)

1. **Pemetaan interface → jalur fisik** (FO vs dua Starlink) belum tercatat
   eksplisit di data — konfirmasi fisik sebelum peta aksi SRLG & angka per-jalur
   dikutip dengan nama jalur. (`03` §5)
2. **Label insiden** (hujan, obstruksi, putus kabel) tidak ada → semua episode,
   tunda, dan alarm bersifat operasional/pendekatan. Tambahkan log cuaca manual
   lalu ulangi hitung tanpa mengubah mesin. (`05` §6)
3. **Headroom hidup**: `connection_stock` (butuh policy read conntrack, interval
   ≥120 s) belum aktif → U masih memakai bobot byte konstan, bukan H(t). (`05` §6)
4. **Autokorelasi residual**: uji ACF residual + bandingkan window-limited
   CUSUM / AR-CuSum sebelum klaim ARL. (`03` §1, rekomendasi R3)

## 4. Batasan yang melekat (untuk 1.7 & sidang)

- **Satu lokasi** RT/RW Net Buru, 3 jalur, M = 2 target publik → generalisasi
  ke skala enterprise/kota lain belum diklaim.
- **Data observasional** — tidak ada manipulasi cuaca; stratifikasi (cuaca, jam
  sibuk, headroom, laju koneksi baru) wajib saat analisis.
- **Read-only + replay** di pra-penelitian → tidak ada bukti perilaku sistem
  tertutup (efek tulis ke router ke trafik pelanggan); bukti itu dihasilkan tahap
  mode bayangan & produksi.
- **Kalibrasi terikat rekaman** (jendela 1.500 siklus dari file tertentu) →
  kalibrasi ulang wajib bila lokasi/periode berubah.

## 5. Jalur berikutnya (dari pra-penelitian ke penelitian utama)

```
[selesai]  kolektor baseline (20 file, 550 MB)
[selesai]  karakterisasi jalur + SRLG empiris        → 03
[selesai]  replay 4 kebijakan + parameter awal        → 05
[berikut]  mode bayangan: D live, A/B/C counterfactual dari stream sama
[berikut]  gerbang write=0 100% ≥ 24 jam → rollout aktif jam sepi
[akhir]    evaluasi H1/H2 (uji-t berpasangan/Wilcoxon, α=0,05, effect size)
```

## Cek pemahaman

1. Mana dari 7 temuan yang **paling menentukan** keberhasilan novelty (K2)?
2. Mengapa item terbuka #1 harus selesai sebelum peta aksi SRLG dikunci?
3. Apa beda batasan "satu lokasi" dengan batasan "data observasional" — dan
   mana yang dijawab oleh mode bayangan?