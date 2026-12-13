# 01. Batas Sistem, Aktor, dan Kualitas

> File ini menetapkan **apa yang masuk dan keluar** dari lingkup arsitektur, siapa
> penggunanya, asumsi yang dipakai, serta target kualitas yang harus dipenuhi.

---

## 1. Pernyataan lingkup

**Termasuk:**

- Tiga jalur WAN produksi pada RT/RW Net di Desa Waeura, Kec. Waplau, Kab. Buru,
  Provinsi Maluku: `FO` (`WAN1`, IndiHome, `ether3-ISP-C`), `SL-A` (`WAN2`,
  Starlink A, `ether1-ISP-A`), dan `SL-B` (`WAN3`, Starlink B, `ether2-ISP-B`).
- Router MikroTik produksi (`RB1100AHx4`, RouterOS `7.22.2`) sebagai eksekutor
  PCC dan pemicu `/ping` per antarmuka WAN.
- Satu Server Controller (mini-PC / Raspberry Pi, Ubuntu Server 22.04 LTS, Python
  3.11.9) yang terhubung melalui port manajemen via **RouterOS API-SSL**
  (`librouteros ≥ 3.2`, port 8729).
- Probe aktif multi-target (`M = 2`: `1.1.1.1` dan `8.8.8.8`), model
  observasi/LLR, CUSUM dua arah, ambang adaptif berbasis kondisi operasional,
  peta aksi SRLG, dan kuantisasi hash minimal-remap.
- Penyimpanan deret waktu berbasis **berkas JSONL** (melanjutkan format
  `Kolektor_Baseline/collector.py`) beserta log keputusan dan evaluasi metrik
  `E`, `U`, `F`, dan QoS sisi klien.
- Pengujian pembanding kebijakan (`A`–`E`) melalui replay offline (memanfaatkan
  rekaman baseline 19 sesi / ~106 jam efektif) dan mode bayangan (*shadow mode*)
  pada stream probe yang sama, dilengkapi pengujian terkendali (`tc/netem` serta
  aktuator pembanding Linux `nftables` `jhash`) pada host Server Controller dan
  segmen uji terpisah.
- Prosedur rollout bertahap: replay offline → mode bayangan → fase aktif (blok
  waktu seimbang A vs D) dengan saklar rollback seketika.

**Tidak termasuk (di luar lingkup, selaras Subbab 1.7 Batasan Masalah):**

- Penggantian perangkat pelanggan (CPE) atau perubahan skema pengalamatan LAN
  pelanggan.
- Optimasi protokol transport (multipath TCP/QUIC) atau pemindahan koneksi yang
  sudah aktif (*in-flight*).
- Pengukuran metrik internal terminal satelit Starlink (gRPC dish) maupun modem
  ONT; pengamatan hanya berbasis probe ujung-ke-ujung (`/ping`) dan statistik
  antarmuka/koneksi router.
- Kontroler terdistribusi multi-lokasi, orkestrasi Kubernetes, atau HA aktif-aktif.
- Penambahan perangkat keras atau NIC probe baru pada jalur data produksi.
- Model prediktif machine learning/MDP penuh sebagai pengambil keputusan utama
  (penurunan ambang memakai aproksimasi analitis orde-pertama Lorden yang
  diverifikasi secara empiris melalui replay).

---

## 2. Aktor dan kepentingan

| Aktor | Tipe | Kepentingan | Interaksi |
|---|---|---|---|
| **Operator jaringan** | manusia | layanan pelanggan stabil, dapat pause/rollback seketika | dashboard LAN, tombol *pause*/rollback, alarm |
| **Peneliti** | manusia | data `E/U/F` dan QoS bersih, eksperimen dapat diulang untuk menguji `H1` dan `H2` | replay JSONL, ekspor data, ganti konfigurasi berversi |
| **Pelanggan RT/RW Net** | manusia | koneksi baru tidak jatuh ke jalur terdegradasi, koneksi aktif tidak terputus | tidak langsung (menerima dampak kualitas layanan) |
| **Router MikroTik produksi** | sistem | meneruskan paket, menjalankan `/ping` per WAN, mengeksekusi pemetaan PCC | RouterOS API-SSL (`librouteros`, port 8729) |
| **ISP (IndiHome, Starlink A & B)** | eksternal | — | menyediakan jalur WAN; kualitas berubah tanpa kendali sistem |
| **Host timer (systemd)** | sistem | memicu loop lambat (120 s), audit, dan rotasi/arsip JSONL | systemd timer |

---

## 3. Asumsi

| # | Asumsi | Dampak bila salah |
|---|---|---|
| A1 | Router menjalankan RouterOS `7.22.2` dengan layanan **`api-ssl` (port 8729)** aktif dan dapat diakses dari subnet manajemen (verifikasi pra-penelitian menunjukkan **REST API tidak dapat digunakan dari luar jaringan**) | adapter API-SSL gagal terhubung; perlu penyesuaian aturan firewall/VPN manajemen |
| A2 | PCC memakai hash per-koneksi dengan NAT/conntrack sehingga koneksi lama tetap pada jalur awalnya | invarian "hanya koneksi baru yang terdampak" tidak berlaku |
| A3 | Dua Starlink pada lokasi yang sama membentuk satu grup SRLG (`G_LEO`); telah terkonfirmasi secara empiris pada studi pendahuluan (peluang degradasi bersamaan 0,57–0,78; gabungan 0,64 atau ~86× peluang dasar) | jika salah satu terminal kelak berpindah lokasi/operator berbeda, grup SRLG harus dipecah di konfigurasi |
| A4 | Router mampu mengeksekusi `/ping count=1 interface=<wan>` keluar tepat melalui antarmuka WAN yang ditentukan (`ether3-ISP-C`, `ether1-ISP-A`, `ether2-ISP-B`) | probe tidak mencerminkan kualitas jalur masing-masing; perlu validasi cabut/isolasi per jalur |
| A5 | Jam kontroler tersinkronisasi (NTP) dan `siklus_k` monotonik | urutan CUSUM dan penyejajaran timestamp dengan klien uji QoS terganggu |
| A6 | Laju koneksi baru `λ` cukup besar sehingga perubahan porsi kelompok hash berdampak nyata pada `E` | estimasi `E` per jam berisik; perlu pengelompokan jendela evaluasi memadai |
| A7 | Beban eksekusi `/ping` (6 paket tiap ~6 s) dan pembacaan tabel koneksi tiap 120 s tidak membebani CPU RB1100AHx4 | jika CPU router naik signifikan, interval baca `connection_stock` dinaikkan atau bacaan dibatasi |

---

## 4. Batasan (constraints)

- **B1 Keamanan:** kredensial API-SSL (`ROS_USER`, `ROS_PASS`) tidak pernah
  disimpan di repositori; dibaca dari berkas `.env` / `/etc/ctrl/ctrl.env`
  dengan izin `600`. Fase bayangan memakai akun `read-only` (`ctrl-ro`),
  sedangkan fase aktif memakai akun terpisah (`ctrl-rw`) yang hak tulisnya
  dibatasi pada aturan mangle PCC.
- **B2 Determinisme:** keputusan pada replay offline harus dapat direproduksi
  secara identik dari berkas JSONL tersimpan dan versi konfigurasi yang sama.
- **B3 Perangkat eksisting:** penelitian memanfaatkan infrastruktur produksi yang
  ada ditambah satu Server Controller kecil; tanpa membeli router baru dan
  tanpa menyisipkan perangkat tambahan di jalur data produksi.
- **B4 Etika operasi:** tidak boleh memutus koneksi pelanggan yang sedang aktif
  dan tidak boleh menyuntikkan gangguan pada trafik pelanggan produksi.
- **B5 Independen terhadap merek perangkat:** logika keputusan (L2–L3) tidak
  memanggil perintah khas RouterOS; seluruh kekhasan perangkat diisolasi pada
  `Actuator adapter` (dibuktikan melalui realisasi pada PCC RouterOS dan
  pembanding Linux `nftables` `jhash`).
- **B6 Cakupan satu lokasi:** evaluasi dilakukan pada satu RT/RW Net dengan tiga
  WAN (1 FO + 2 Starlink); arsitektur tetap dirancang berbasis konfigurasi agar
  dapat direplikasi di lokasi lain tanpa menulis ulang kode inti.

---

## 5. Target kualitas (atribut arsitektur)

Angka adalah **target desain**, bukan hasil yang sudah terbukti secara final.
Pengujian hipotesis `H1` dan `H2` didefinisikan pada Bab II Subbab 2.6–2.7
`proposal_baru.docx` (diringkas di `08_PEMETAAN_KE_PROPOSAL.md`).

| Atribut | Skenario | Target | Cara memverifikasi |
|---|---|---|---|
| Ketersediaan data plane | kontroler mati total / kabel manajemen putus | forwarding pelanggan 100% tetap jalan | uji cabut/hentikan kontroler |
| Latensi proses keputusan | setelah sampel probe diterima | p95 ≤ 250 ms (komputasi L3); ≤ 800 ms dengan tulis API-SSL | `decision_log.latency_ms` |
| Tulis berbasis kejadian | siklus tanpa transisi status | 0 panggilan tulis ke router | hitung record `decision_log` dengan `write = true` |
| Ketahanan API-SSL | router menolak / timeout 3× berturut | pertahankan peta terakhir + rollback/alarm | uji injeksi galat koneksi API-SSL |
| Konsistensi state | restart kontroler | `S↓/S↑`, `status`, dan `bucket_map` pulih | uji restart di tengah siklus |
| Keterlacakan | setiap penulisan ke router | 100% tercatat pada JSONL `decision_log` | verifikasi jumlah tulis adapter = jumlah record `write=true` |
| Pengendalian rekonfigurasi (`H1`) | skenario D vs B & C pada `U` setara | `E` dan `F` lebih rendah (uji berpasangan, `α = 0,05`) | analisis replay & mode bayangan |
| Penurunan paparan & perbaikan QoS (`H2`) | skenario D vs A (PCC statis 1:1:1) | `E` lebih rendah; delay, jitter, loss turun & throughput naik | uji berpasangan / Mann–Whitney U blok seimbang |

---

## 6. Antarmuka dengan dunia luar

| Batas | Arah | Mekanisme | Data |
|---|---|---|---|
| Router produksi (`probe`) | keluar/masuk | RouterOS API-SSL port 8729 (`/ping`) | perintah ping `M = 2` target per antarmuka WAN → `rtt_ms`, `success` |
| Router produksi (`baca`) | masuk | RouterOS API-SSL port 8729 (`/print`) | `/ip/firewall/connection/print`, `/ip/firewall/mangle/print`, `/interface/print`, `/ip/route/print`, `/system/resource/print` |
| Router produksi (`tulis`, fase aktif) | keluar | RouterOS API-SSL port 8729 (`/set`) | pembaruan `new-routing-mark` pada aturan mangle PCC yang berubah |
| Operator | masuk/keluar | HTTP dashboard (LAN manajemen saja) | status jalur, grafik CUSUM, pause, rollback ke nominal |
| Peneliti | masuk/keluar | CLI + berkas JSONL / ekspor CSV/Parquet | rekaman probe, log keputusan, hasil replay & uji statistik |
| NTP | masuk | UDP 123 | sinkronisasi waktu UTC (`ts_utc`) |

---

## 7. Inti pembeda arsitektur usulan

Tiga sifat yang membedakan arsitektur usulan dari PCC statis maupun failover
berbasis ambang tetap:

1. **Ambang adaptif berbasis kondisi operasional.** Pasangan ambang `h↓` dan
   `h↑` diturunkan dari fungsi objektif konsekuensi keputusan per-koneksi
   (biaya keputusan salah, biaya penundaan, laju kejadian `ν`, lama paparan
   `E[min(L, G)]`, dan kapasitas cadangan `H(t)`), bukan tebakan heuristik.
2. **Peta aksi sadar risiko bersama (SRLG).** Evakuasi salah satu Starlink
   diarahkan ke FO, bukan ke Starlink lain yang berbagi cuaca dan konstelasi
   (`G_LEO`).
3. **Kuantisasi hash perubahan minimal.** Pembaruan PCC memindahkan kelompok
   sesedikit mungkin (Pers. 10) dan hanya menulis ke router saat pemetaan
   benar-benar berubah, sehingga koneksi aktif tetap aman dan `F` rendah.

---

## Cek pemahaman

1. Mengapa arsitektur ini tidak menggunakan RouterOS REST API dan tidak memakai
   NIC probe terpisah di jalur data produksi?
2. Sebutkan tiga hal yang secara eksplisit berada di luar lingkup penelitian.
3. Mengapa asumsi A2 (komitmen per-koneksi via NAT/conntrack) penting bagi
   keamanan operasi saat rollback?
4. Mengapa fase bayangan dan fase aktif dipisahkan ke dua akun RouterOS berbeda
   (`ctrl-ro` dan `ctrl-rw`)?
5. Bagaimana arsitektur ini membuktikan sifat independen terhadap merek
   perangkat tanpa mengganti router produksi?
