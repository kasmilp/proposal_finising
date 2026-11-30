# 09. Keputusan Arsitektur (ADR)

> Catatan keputusan yang **mahal untuk dibalik**. Format: konteks → keputusan →
> alternatif yang ditolak → konsekuensi. Nomor ADR stabil; jangan hapus, tandai
> "digantikan oleh ADR-xx".

---

## ADR-01 — Kontroler di luar router

**Konteks.** Keputusan pembagian beban butuh pengamatan jangka panjang dan
perhitungan biaya; router murah membatasi CPU, memori, dan kemampuan scripting.

**Keputusan.** Semua logika L2–L5 berjalan di server Linux eksternal; router
hanya mengeksekusi pemetaan.

**Alternatif ditolak.**
- *Script RouterOS di router*: membebani CPU data plane, sulit diuji, terikat
  vendor, tidak bisa menyimpan riwayat panjang.
- *Kontroler terdistribusi*: berlebihan untuk satu lokasi dan menambah bagian
  yang bisa gagal.

**Konsekuensi.**
- (+) Netral-vendor, dapat diuji offline, state dapat diaudit.
- (−) Ada jalur dependensi ke LAN manajemen; harus ada fail-safe nominal.

---

## ADR-02 — Data plane mandiri (fail-static)

**Konteks.** Kontroler bisa mati, kehilangan jaringan, atau crash.

**Keputusan.** Router menyimpan peta terakhir dan terus meneruskan trafik tanpa
kontroler. Kontroler tidak pernah menjadi *inline*.

**Alternatif ditolak.** *Inline kontroler* (semua trafik melewati kontroler):
menambah titik gagal, menurunkan throughput, mengubah topologi pelanggan.

**Konsekuensi.**
- (+) Kegagalan kontroler tidak memutus layanan.
- (−) Keputusan bisa "basi" sampai kontroler pulih; harus ada alarm.

---

## ADR-03 — CUSUM dua arah, bukan skoring sesaat

**Konteks.** Skoring SAW/AHP/TOPSIS menilai kondisi sesaat tanpa memori; satu
sampel transien bisa membalik keputusan.

**Keputusan.** Memakai CUSUM yang mengakumulasi LLR, dengan dua statistik
(`S↓` untuk degradasi, `S↑` untuk pemulihan).

**Alternatif ditolak.**
- *Skoring multi-kriteria*: tidak ada memori lintas waktu.
- *ML prediktif*: butuh label besar; akurasi pada Starlink belum terbukti.
- *k-sampel berturut*: punya memori tetapi tidak menimbang kekuatan bukti.

**Konsekuensi.**
- (+) Ringan, optimal secara teori untuk deteksi perubahan, ambang dapat dikaitkan
  dengan biaya.
- (−) Perlu kalibrasi LLR; model dua nilai menyederhanakan realitas.

---

## ADR-04 — Ambang dari biaya, bukan tebakan

**Konteks.** Histeresis di literatur umumnya heuristik dan simetris.

**Keputusan.** `h↓` dan `h↑` adalah fungsi dari `C_salah`, `C_tunda`, `ν`, dan
`β(H)`, dihitung loop lambat dan diberi versi.

**Alternatif ditolak.** *Ambang tetap dari pengalaman operator*: tidak
menyesuaikan headroom; sulit dipertahankan saat kondisi berubah.

**Konsekuensi.**
- (+) Asimetri menyesuaikan biaya nyata; dapat diuji sensitivitasnya (×2/×4/×8).
- (−) Butuh estimasi `λ, L, G, H`; bila estimasi gagal, ambang menjadi *stale*.

---

## ADR-05 — Peta aksi sadar SRLG

**Konteks.** Dua Starlink berbagi risiko (hujan, obstruksi, konstelasi).

**Keputusan.** Beban dari Starlink yang dievakuasi dialihkan ke FO; beban FO
dialihkan ke LEO yang sehat secara proporsional; bila semua dievakuasi, kembali
nominal.

**Alternatif ditolak.** *Bagi rata ke jalur sehat mana pun*: memindahkan beban
antar-Starlink tidak menambah keamanan dan bisa memperburuk antrean.

**Konsekuensi.**
- (+) Evakuasi benar-benar mengurangi risiko.
- (−) Ketergantungan pada FO meningkat saat LEO buruk; jika FO terbatas, `U` naik
  (dinyatakan sebagai trade-off, bukan bug).

---

## ADR-06 — Kuantisasi minimal-remap

**Konteks.** PCC hanya bisa merealisasikan rasio dalam kelipatan `1/N`; setiap
remap memengaruhi koneksi baru pada bucket yang pindah.

**Keputusan.** Hitung target bucket, lalu pertahankan sebanyak mungkin bucket
pada jalur asalnya; pindahkan hanya yang diperlukan. Catat `remap_count` dan
`bucket_delta`.

**Alternatif ditolak.**
- *Tulis ulang seluruh peta setiap transisi*: F tinggi, banyak koneksi baru
  "dilempar" tanpa alasan.
- *Consistent hashing dengan ring baru*: menambah kompleksitas tanpa manfaat
  tambahan pada `N` kecil.

**Konsekuensi.**
- (+) F rendah, perubahan dapat diaudit per bucket.
- (−) Peta bisa "terjebak" pada susunan suboptimal; mitigasi: rekonsiliasi
  berkala saat pemeliharaan.

---

## ADR-07 — SQLite sebagai store fase penelitian

**Konteks.** Satu penulis, volume sedang, butuh transaksi dan query SQL.

**Keputusan.** SQLite mode WAL, satu file, backup `VACUUM INTO`.

**Alternatif ditolak.**
- *InfluxDB/TimescaleDB*: operasional lebih berat untuk satu lokasi; dapat
  dipindah nanti karena `Store` adalah satu-satunya adaptor.
- *File CSV langsung*: tidak ada transaksi, rawan korup.

**Konsekuensi.**
- (+) Sederhana, portabel, cukup untuk replikasi eksperimen.
- (−) Tidak cocok untuk penulisan paralel skala besar; perlu agregasi retensi.

---

## ADR-08 — `TIDAK_DIKETAHUI` diperlakukan SEHAT sementara

**Konteks.** Saat startup atau alat ukur rusak, belum ada data valid. Memilih
DIEVAKUASI akan mengevakuasi semua jalur dan memicu badai tulis.

**Keputusan.** Status `TIDAK_DIKETAHUI` diperlakukan SEHAT untuk peta aksi, tetapi
ditandai `provisional=true`; transisi hanya terjadi setelah `k` siklus valid.

**Alternatif ditolak.** *Fail-closed ke nominal lalu evakuasi semua*: menyebabkan
gangguan tanpa bukti.

**Konsekuensi.**
- (+) Tidak ada evakuasi massal karena kegagalan alat ukur.
- (−) Bisa membawa beban di jalur buruk selama masa buta; karena itu ada alarm
  `BLIND` dan `K` dibatasi kecil.

---

## ADR-09 — Event-driven write, bukan periodik

**Konteks.** Menulis ke router setiap siklus menaikkan F dan beban kontroler tanpa
manfaat bila peta tidak berubah.

**Keputusan.** Tulis hanya saat `bucket_map` berubah; selain itu tidak ada
panggilan tulis.

**Alternatif ditolak.** *Sinkronisasi periodik*: menambah tulis yang tidak perlu,
menyulitkan audit sebab-akibat.

**Konsekuensi.**
- (+) F mencerminkan keputusan nyata; log bersih.
- (−) Jika router berubah di luar kontroler, perlu rekonsiliasi eksplisit
  (dilakukan saat startup/reboot).

---

## ADR-10 — Satu penulis keputusan

**Konteks.** Banyak komponen bisa tergoda memanggil API router.

**Keputusan.** Hanya `Actuator adapter` memegang kredensial tulis; semua aksi
melewati `Safety supervisor`.

**Alternatif ditolak.** *Setiap komponen boleh menulis*: tidak ada titik tunggal
untuk validasi, rollback, dan audit.

**Konsekuensi.**
- (+) Invarian dapat ditegakkan di satu tempat; audit lengkap.
- (−) Semua perubahan harus melalui antarmuka C8; menambah satu lapisan.

---

## ADR-11 — Modul kebijakan yang dapat diganti

**Konteks.** Penelitian membandingkan A–E; kebijakan B/C/E harus berjalan pada
data yang sama.

**Keputusan.** C4 dan C5 adalah modul dengan antarmuka
`decide(state, sample, params) -> transition?`; `scenario.name` memilih
implementasinya; replay memakai adapter `null`.

**Alternatif ditolak.** *Fork kode per skenario*: divergen, sulit memastikan
perbandingan adil.

**Konsekuensi.**
- (+) Perbandingan terkontrol; satu basis kode.
- (−) Antarmuka harus dijaga stabil; perubahan memengaruhi semua skenario.

---

## ADR-12 — Konfigurasi berversi, kredensial di environment

**Konteks.** Eksperimen butuh reproduksibilitas; repo tidak boleh menyimpan
rahasia.

**Keputusan.** Konfigurasi disimpan sebagai `config_version` (hash + payload) di
store dan git (tanpa rahasia); kredensial hanya di `/etc/ctrl/ctrl.env`.

**Alternatif ditolak.** *Konfigurasi di dalam kode*: mengubah perilaku butuh
deploy ulang; sulit mereproduksi hasil lama.

**Konsekuensi.**
- (+) Setiap keputusan dapat dilacak ke konfigurasi tertentu.
- (−) Perlu disiplin validasi dan migrasi saat format berubah.

---

## Ringkasan

| ADR | Keputusan | Alasan utama |
|---|---|---|
| 01 | Kontroler eksternal | netral-vendor, dapat diuji |
| 02 | Data plane mandiri | ketersediaan layanan |
| 03 | CUSUM dua arah | memori + menimbang bukti |
| 04 | Ambang dari biaya | novelty, adaptif terhadap headroom |
| 05 | Peta aksi SRLG | evakuasi benar-benar aman |
| 06 | Minimal remap | F rendah |
| 07 | SQLite | kesederhanaan fase penelitian |
| 08 | `TIDAK_DIKETAHUI` = SEHAT sementara | hindari evakuasi massal |
| 09 | Event-driven write | audit bersih |
| 10 | Satu penulis | invarian & rollback |
| 11 | Kebijakan dapat diganti | perbandingan adil A–E |
| 12 | Config berversi | reproduksibilitas |

---

## Cek pemahaman

1. Mengapa ADR-02 disebut *fail-static*, bukan *fail-safe*?
2. Apa risiko ADR-08, dan bagaimana ia dibatasi?
3. Mengapa ADR-06 bisa membuat peta "terjebak", dan apa mitigasinya?
4. ADR mana yang paling sulit dibalik, dan mengapa?
5. Mengapa modul kebijakan harus dapat diganti (ADR-11)?
