# 02. Arsitektur Sistem

> **Subbab sumber:** 2.5.1 (hlm 18), 2.5.6 (hlm 24), 2.3 (hlm 15–17), 2.4 (hlm 16–17).
> **Gambar:** 8 (Gambaran Umum Arsitektur, hlm 19) dan 11 (Main flowchart, hlm 25).
> **Prasyarat:** `01_RESEARCH_GAP.md`.
> **Tujuan:** dapat menjelaskan *siapa melakukan apa, di mana, seberapa cepat, dan mengapa dipisah begitu*.

---

## 2.1 Gambaran satu paragraf

Sistem terdiri atas **tiga jalur WAN** pada satu Router MikroTik — WAN1 untuk
FO, WAN2 untuk Starlink A, WAN3 untuk Starlink B — ditambah jalur LAN menuju
Switch Client dan port manajemen menuju **Server Controller** [F, 2.5.1]. Kontroler
berada **di luar data plane** dan terhubung lewat **RouterOS API-SSL**: ia
memerintahkan router menjalankan `/ping` ke setiap target melalui setiap antarmuka
WAN, membaca stok tabel koneksi, dan pada fase aktif menulis kembali pemetaan
kelompok hash [F, 2.5.1].

```
                        ┌──────────────────────────────┐
                        │      SERVER CONTROLLER       │
                        │  (di luar data plane)        │
                        │                              │
                        │  loop cepat  (Δt ≈ 6 s)      │
                        │  loop lambat (2 menit)       │
                        └───────────┬──────────────────┘
                                    │ RouterOS API-SSL
                    ┌───────────────┴───────────────┐
                    │      ROUTER MIKROTIK          │
                    │  WAN1        WAN2      WAN3   │
                    └───┬───────────┬─────────┬─────┘
                        │           │         │
                     FO/ISP     Starlink A  Starlink B
                        │           │         │
                   ┌────┴───────────┴─────────┴────┐
                   │   Switch Client  → pelanggan  │
                   └───────────────────────────────┘
```

---

## 2.2 Komponen satu per satu

Format tiap komponen: **fungsi → mengapa perlu → data masuk → proses → keluaran
→ hubungan**. Ini format yang akan Anda pakai saat menjawab "jelaskan arsitektur".

### 2.2.1 Tiga jalur WAN (FO, Starlink A, Starlink B)

| Aspek | Isi |
|---|---|
| **Fungsi** | Menyediakan tiga jalur dengan karakteristik berbeda untuk dibagi bebannya. |
| **Mengapa perlu** | Heterogenitas adalah inti masalah: FO stabil tetapi kapasitas terbatas; LEO berkapasitas lebih besar tetapi punya transien periodik (~15 detik) [F, 1.2.2]. Perbedaan inilah yang membuat satu kebijakan tunggal tidak memadai. |
| **Data masuk** | Trafik pelanggan (LAN → WAN) dan probe (`/ping`) dari kontroler. |
| **Proses** | Meneruskan koneksi menurut *routing mark* / kelompok hash yang ditetapkan mangle. |
| **Keluaran** | Statistik antarmuka, hasil ping, isi tabel koneksi — dibaca kontroler. |
| **Hubungan** | Objek yang diamati (probe) sekaligus objek yang diaktuasi (pemetaan). |

**Poin kritis untuk penguji** [F, 1.2.2 + 1.2.9]: kedua Starlink **berbagi risiko**
(cuaca dan konstelasi yang sama) sehingga membentuk **SRLG**. Konsekuensinya
langsung pada peta aksi: memindahkan beban dari Starlink A ke Starlink B **bukan**
mitigasi, karena keduanya bisa gagal bersamaan. Data pendahuluan mendukung:
peluang B ikut buruk ketika A buruk = **0,57–0,78** (gabungan 0,64) [F, hlm 4].

### 2.2.2 Router MikroTik sebagai aktuator

| Aspek | Isi |
|---|---|
| **Fungsi** | Mengeksekusi keputusan: menjalankan probe dan menetapkan pemetaan koneksi ke jalur. |
| **Mengapa perlu** | Keputusan tanpa aktuator tidak bernilai. MikroTik dipilih karena PCC adalah mekanisme nyata yang dipakai jaringan seperti lokasi penelitian [F, 1.2.3–1.2.4]. |
| **Data masuk** | Perintah `/ping` (dari kontroler); aturan mangle dengan `per-connection-classifier` yang ditulis kontroler. |
| **Proses** | Menjalankan ping per antarmuka; mengklasifikasi koneksi baru ke kelompok hash menurut rasio aktif. |
| **Keluaran** | Hasil ping (RTT/hilang), stok tabel koneksi, penghitung `connection-state=new`. |
| **Hubungan** | Sumber data **dan** titik tulis. Karena itu penting bahwa komputasi deteksi tidak berjalan di router. |

**Mengapa kontroler harus di luar router** [F, 2.5.1]: agar "komputasi deteksi
tidak membebani router". Router hanya melakukan penjumlahan/perbandingan ringan
di jalur data; seluruh estimasi berat ada di kontroler.

### 2.2.3 Server Controller

| Aspek | Isi |
|---|---|
| **Fungsi** | Otak sistem: mengamati, menghitung statistik, memutuskan, menulis pemetaan, mencatat audit. |
| **Mengapa perlu** | Memisahkan *control plane* dari *data plane* — pola yang juga dipakai pada agregasi banyak ISP heterogen [F, 1.2.9, Ali et al., 2025]. |
| **Data masuk** | Hasil probe, stok koneksi, laju koneksi baru, status antarmuka, parameter kalibrasi (q₀, q₁, ν, C_salah, C_tunda). |
| **Proses** | **Loop cepat**: bentuk pola → LLR → CUSUM → bandingkan ambang → transisi status. **Loop lambat**: estimasi λ, L, H → perbarui ambang. |
| **Keluaran** | Status jalur, bobot target, `bucket_map`, log keputusan (JSONL). |
| **Hubungan** | Satu-satunya komponen yang "melihat" semua jalur sekaligus — karena itu satu-satunya yang bisa memutuskan peta aksi (SRLG). |

**Perluasan dari apa yang sudah ada** [F, 2.5.1]: modul pengamatan merupakan
perluasan dari **kolektor baseline** yang dipakai pada studi pendahuluan. Ini
penting untuk menjawab "apakah ini sistem baru dari nol?" — bukan: kolektornya
sudah terbukti jalan, yang baru adalah lapisan keputusannya.

### 2.2.4 RouterOS API-SSL

| Aspek | Isi |
|---|---|
| **Fungsi** | Kanal perintah/kendali antara kontroler dan router. |
| **Mengapa perlu** | Kontroler harus bisa menyuruh ping dan menulis mangle tanpa masuk ke jalur data. |
| **Data masuk/keluar** | Perintah (`/ping`, baca `/ip/firewall/connection`, tulis `/ip/firewall/mangle`). |
| **Proses** | Sinkron, berurutan; hasil dikembalikan sebagai respons API. |
| **Keluaran** | Data mentah untuk disimpan sebagai record. |
| **Hubungan** | Menentukan **batas kecepatan** loop cepat: satu putaran ping 6 buah (3 WAN × 2 target) menentukan Δt realistis ≈ 6 detik [F, 2.5.3]. |

### 2.2.5 Probe (pengamatan kualitas jalur)

| Aspek | Isi |
|---|---|
| **Fungsi** | Menghasilkan bukti kondisi jalur setiap siklus. |
| **Mengapa perlu** | Tanpa pengamatan berurutan, tidak ada "akumulasi bukti" — dan CUSUM tidak punya masukan. |
| **Data masuk** | Alamat target (1.1.1.1, 8.8.8.8), antarmuka WAN. |
| **Proses** | Satu paket `/ping` per target per WAN per siklus; sampel dinyatakan **buruk** bila hilang atau RTT > median bergulir 900 s + 30 ms [F, 2.5.3]. |
| **Keluaran** | Record `probe`: timestamp, siklus, link_id, rtt_ms, success, bad. |
| **Hubungan** | Titik masuk seluruh rantai data (lihat `03`). |

### 2.2.6 Loop cepat (deteksi & keputusan)

| Aspek | Isi |
|---|---|
| **Skala waktu** | Per siklus probe, Δt ≈ 6 detik pada kolektor baseline [F, 2.5.3]. |
| **Isi** | Pola → LLR → perbarui S↓/S↑ → bandingkan ambang → (bila transisi) peta aksi + kuantisasi + tulis. |
| **Mengapa dipisah** | Hanya penjumlahan dan perbandingan; ringan, bisa berjalan tiap 6 detik. |
| **Keluaran** | Status jalur, perubahan pemetaan (bila ada), log keputusan. |

### 2.2.7 Loop lambat (estimasi & pembaruan ambang)

| Aspek | Isi |
|---|---|
| **Skala waktu** | Setiap **2 menit** [F, 2.5.6]. |
| **Isi** | Baca stok koneksi N per connection mark, laju koneksi baru λ, perkirakan umur koneksi L dengan hukum Little, perbarui headroom H, hitung ulang h↓ dan h↑ [F, 2.5.6]. |
| **Mengapa dipisah** | Estimasi biaya lebih mahal dan lebih lambat berubah daripada keputusan deteksi; menjalankannya tiap 6 detik akan boros tanpa manfaat. |
| **Penting** | q₀ **hanya** diperbarui melalui kalibrasi berlabel [F, 2.5.6] — bukan diperbarui otomatis tiap 2 menit. Ini pembeda yang mudah ditanyakan. |

### 2.2.8 nftables Linux (realisasi pembanding)

| Aspek | Isi |
|---|---|
| **Fungsi** | Membuktikan mekanisme tidak bergantung vendor. |
| **Mengapa perlu** | Kalau hanya diuji di RouterOS, kelemahan yang muncul bisa jadi artefak platform. |
| **Proses** | Operasi yang setara dengan PCC: pembaruan peta `numgen`/`jhash` ke tanda rute [F, 2.5.5]. |
| **Keluaran** | Metrik yang bisa dibandingkan langsung dengan RouterOS. |
| **Hubungan** | Bukan jalur produksi; berfungsi sebagai **uji netralitas**. |

---

## 2.3 Mana yang umum, mana yang kontribusi

Ini bagian yang harus Anda hafal, karena penguji akan bertanya "yang mana
karyamu?".

| Bagian | Status | Alasan |
|---|---|---|
| Tiga WAN heterogen + PCC | **Umum** | Konfigurasi lazim; proposal sendiri menyebut PCC sebagai mekanisme yang sudah dipakai [F, 1.2.4] |
| Kontroler eksternal via API | **Umum (pola dikenal)** | "offloading controller" sudah ada [F, 1.2.9] |
| Probe multi-target + model pola | **Adopsi + penyederhanaan** | Model pola 2 target adalah pilihan desain Anda; idenya dari QCD |
| CUSUM dua arah | **Adopsi** | Optimal sejak Lorden (1971) [F, 1.2.6] |
| **Pemisahan dua loop** | **Kontribusi arsitektur (lemah)** | Pembagian kerja cepat/lambat memungkinkan ambang adaptif berjalan ringan — sebut sebagai **desain**, bukan temuan |
| **Lapisan keputusan (ambang adaptif + peta aksi + kuantisasi)** | **Kontribusi utama** | Ini yang tidak ada di pekerjaan lain [F, 1.2.10] |
| nftables sebagai pembanding | **Kontribusi implementasi** | Bukti netralitas vendor |

### Kalimat aman untuk seminar

> "Arsitekturnya sengaja sederhana: tiga WAN, satu router sebagai aktuator, satu
> kontroler di luar data plane. Yang saya klaim bukan arsitekturnya, melainkan
> **lapisan keputusan** yang berjalan di atasnya — dan dua skala waktu dipilih
> supaya lapisan itu bisa berjalan tiap 6 detik tanpa membebani router."

---

## 2.4 Alur satu putaran (loop cepat) — narasi 6 langkah

[F, 2.5.6 + Gambar 11]

1. Setiap Δt, perintahkan router `/ping` ke M target melalui setiap antarmuka WAN
   (API-SSL), simpan sebagai record JSONL.
2. Bentuk pola `y_k`, hitung LLR `ℓ(y_k)`, perbarui S↓ dan S↑ setiap jalur.
3. Bandingkan statistik dengan ambang aktif; **jika dan hanya jika** terjadi
   transisi status, hitung bobot target lewat peta aksi.
4. Kuantisasi bobot ke N kelompok dengan perubahan minimal.
5. Tulis pemetaan ke router **hanya bila berubah**; catat log keputusan.
6. Kembali ke langkah 1.

Perhatikan langkah 3 dan 5: keduanya berbasis **kejadian**, bukan tiap siklus
[F, 2.5.5]. Ini yang menekan F tanpa mengorbankan deteksi.

---

## 2.5 Kesalahan pemahaman yang sering terjadi

| Salah | Benar |
|---|---|
| "Kontroler mengirim trafik pelanggan" | Tidak. Kontroler hanya mengirim **perintah**; trafik tetap lewat router. [F] |
| "Loop lambat memperbarui q₀" | Tidak. q₀ hanya dari **kalibrasi berlabel**; loop lambat memperbarui λ, L, H, dan ambang. [F, 2.5.6] |
| "nftables adalah cadangan produksi" | Tidak. Ia **pembanding** untuk menguji netralitas vendor. [F, 1.5] |
| "Probe mengukur throughput" | Tidak. Probe mengukur RTT dan kehilangan satu paket; throughput diukur di QoS sisi klien. [F, 2.5.3 vs 2.6.1] |

---

## Ringkasan inti

- Tiga WAN heterogen + satu router aktuator + satu kontroler di luar data plane.
- **Dua loop**: cepat (6 s) untuk deteksi/keputusan; lambat (2 menit) untuk estimasi
  biaya dan pembaruan ambang.
- Kontribusi ada di **lapisan keputusan**, bukan di arsitektur jaringan.
- nftables = pembanding netral-vendor, bukan jalur produksi.

## Hubungan dengan penelitian Anda

Arsitektur inilah yang membuat formulasi di `04` **bisa dijalankan**: loop cepat
butuh Δt kecil (karena itu probe 6 detik), loop lambat butuh estimasi λ/L/H
(karena itu 2 menit). Tanpa pemisahan ini, ambang adaptif akan terlalu mahal
untuk dihitung tiap siklus — dan itulah alasan teknis di balik pilihan desain.

---

## Cek pemahaman

1. Mengapa komputasi deteksi tidak dijalankan di router? Sebutkan dua alasan
   (satu teknis, satu arsitektural).
2. Apa yang diperbarui loop lambat, dan apa yang **tidak** boleh diperbaruinya?
3. Kalau penguji bertanya "mana bagian arsitektur yang baru?", apa jawaban Anda
   dalam dua kalimat?

<details>
<summary>Kunci ringkas</summary>

1. Teknis: CPU router terbatas, komputasi akan mengganggu forwarding.
   Arsitektural: memisahkan control plane dari data plane agar keputusan dapat
   diaudit dan direplikasi (dan agar aktuator bisa diganti: PCC ↔ nftables).
2. Loop lambat memperbarui λ, L, H, dan ambang h↓/h↑. **Tidak** memperbarui q₀ —
   q₀ hanya dari kalibrasi berlabel [F, 2.5.6].
3. "Arsitekturnya konvensional: tiga WAN + satu aktuator + kontroler eksternal.
   Kebaruan ada pada lapisan keputusan yang berjalan di atasnya, dan pemisahan
   dua skala waktu adalah pilihan desain agar lapisan itu ringan."

</details>
