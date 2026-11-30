# 01. Batas Sistem, Aktor, dan Kualitas

> File ini menetapkan **apa yang masuk dan keluar** dari lingkup arsitektur, siapa
> penggunanya, asumsi yang dipakai, serta target kualitas yang harus dipenuhi.

---

## 1. Pernyataan lingkup

**Termasuk:**

- Tiga jalur WAN produksi: `WAN1` FO (IndiHome), `WAN2` Starlink A, `WAN3` Starlink B.
- Router MikroTik produksi (RB1100AHx4, RouterOS 7.22.2) sebagai aktuator PCC.
- Satu server kontroler (mini-PC / Raspberry Pi, Ubuntu 22.04, Python 3.11.9).
- Probe aktif multi-target (`M = 2`), model observasi/LLR, CUSUM dua arah,
  ambang asimetris sadar biaya, peta aksi SRLG, kuantisasi hash minimal-remap.
- Penyimpanan deret waktu + log keputusan + metrik E/U/F.
- Gateway uji paralel untuk menjalankan kebijakan pembanding (B, C, E) tanpa
  menyentuh trafik pelanggan.
- Prosedur rollout: replay offline → gateway uji → shadow mode → aktif.

**Tidak termasuk (di luar lingkup fase ini):**

- Penggantian perangkat pelanggan (CPE) atau perubahan topologi LAN pelanggan.
- Optimasi protokol transport (mis. multipath TCP/QUIC) di sisi klien.
- Kontroler terdistribusi multi-lokasi, orkestrasi Kubernetes, HA aktif-aktif.
- Model prediktif machine learning sebagai pengambil keputusan.
- Penagihan/akuntansi ISP dan manajemen SLA komersial.

---

## 2. Aktor dan kepentingan

| Aktor | Tipe | Kepentingan | Interaksi |
|---|---|---|---|
| **Operator jaringan** | manusia | layanan stabil, bisa rollback cepat | dashboard, tombol *pause*/rollback, alarm |
| **Peneliti** | manusia | data E/U/F bersih, eksperimen dapat diulang | replay, ekspor data, ganti konfigurasi |
| **Pelanggan RT/RW Net** | manusia | koneksi baru tidak jatuh ke jalur buruk | tidak langsung (menerima dampak) |
| **Router produksi** | sistem | meneruskan paket, mengeksekusi pemetaan | REST API baca/tulis |
| **Gateway uji** | sistem | menjalankan kebijakan pembanding | API/injeksi gangguan |
| **ISP (IndiHome, Starlink)** | eksternal | — | menyediakan jalur; kualitas berubah tanpa kendali kita |
| **Cron / timer host** | sistem | memicu loop lambat & housekeeping | systemd timer |

---

## 3. Asumsi

| # | Asumsi | Dampak bila salah |
|---|---|---|
| A1 | Router mendukung RouterOS ≥ 7.x dengan REST API aktif | adapter harus diganti (SSH/librouteros) |
| A2 | PCC memakai hash per-koneksi; koneksi lama tetap di jalur awal (conntrack) | invarian "hanya koneksi baru" tidak berlaku |
| A3 | Dua Starlink berbagi risiko (SRLG) sehingga korelasi degradasi tinggi | peta aksi SRLG jadi terlalu konservatif |
| A4 | Kontroler dapat menjangkau ketiga WAN untuk probe (source-based routing) | probe tidak mewakili jalur sebenarnya |
| A5 | Jam kontroler stabil (NTP) dan `cycle_k` monotonik | urutan CUSUM rusak saat restart |
| A6 | Beban koneksi baru cukup besar sehingga rasio bucket bermakna | estimasi E berisik |
| A7 | Operator bersedia menerima sedikit penundaan deteksi demi F rendah | penyetelan ambang perlu diubah |

---

## 4. Batasan (constraints)

- **B1 Keamanan:** kredensial tulis router tidak boleh berada di repo; disimpan di
  file environment dengan izin terbatas.
- **B2 Determinisme:** keputusan harus dapat direproduksi dari data tersimpan.
- **B3 Biaya:** perangkat penelitian memakai perangkat yang sudah ada + satu
  server kecil; tanpa pembelian router tambahan wajib.
- **B4 Etika operasi:** tidak boleh memutus koneksi pelanggan yang sedang aktif.
- **B5 Netral-vendor:** logika keputusan tidak boleh memanggil perintah khas
  RouterOS; semua kekhasan vendor berada di `Actuator adapter`.
- **B6 Satu lokasi:** generalisasi ke jaringan lain tidak diklaim; arsitektur
  harus tetap dapat dipasang ulang dengan konfigurasi, bukan tulis ulang kode.

---

## 5. Target kualitas (atribut arsitektur)

Angka adalah **target desain**, bukan hasil yang sudah terbukti. Pembuktiannya
ada di skenario A–E (`../pembelajaran_proposal/07_SKENARIO_DAN_HIPOTESIS.md`).

| Atribut | Skenario | Target | Cara memverifikasi |
|---|---|---|---|
| Ketersediaan data plane | kontroler mati total | forwarding 100% tetap jalan | uji cabut kontroler saat beban |
| Latensi loop cepat | setiap siklus | p95 ≤ 250 ms dari sampel ke keputusan | `decision_log.latency_ms` |
| Tulis event-driven | operasi normal | 0 tulis saat tidak ada transisi | hitung `write_count` per jam |
| Ketahanan API | router menolak 3× berturut | fallback peta terakhir + alarm | uji injeksi galat |
| Konsistensi state | restart kontroler | status & peta pulih dari `Store` | uji restart di tengah siklus |
| Keterlacakan | setiap tulis | 100% punya `decision_log` | query SQL `write_count = log_count` |
| Flapping | dibanding skenario B/C | F lebih rendah pada U setara | analisis per jam |
| Paparan | dibanding baseline | E lebih rendah pada U setara | kurva E–U |

---

## 6. Antarmuka dengan dunia luar

| Batas | Arah | Mekanisme | Data |
|---|---|---|---|
| Router produksi | keluar | HTTPS REST | probe statistik, tulis routing-mark |
| Tabel koneksi | masuk | REST `/ip/firewall/connection` (snapshot) | λ, L, byte, dst |
| Gateway uji | keluar | REST/SSH | konfigurasi pembanding |
| Operator | masuk | HTTP dashboard (LAN) | status, riwayat, aksi |
| Peneliti | masuk | CLI + ekspor CSV/Parquet | sampel, keputusan, metrik |
| NTP | masuk | UDP 123 | waktu |

---

## 7. Apa yang membuat arsitektur ini "usulan"

Tiga hal yang membedakan dari PCC statis dan dari failover biasa:

1. **Keputusan punya model biaya.** Ambang bukan angka tebakan; ia fungsi dari
   `C_salah`, `C_tunda`, laju perubahan `ν`, dan headroom `H`.
2. **Aksi sadar risiko bersama.** Evakuasi Starlink diarahkan ke FO, bukan ke
   Starlink lain, karena keduanya berada di SRLG yang sama.
3. **Perubahan diminimalkan.** Kuantisasi memilih pemetaan dengan remap terkecil,
   sehingga F rendah dan koneksi baru tidak "dilempar" tanpa alasan.

---

## Cek pemahaman

1. Sebutkan tiga hal yang berada di luar lingkup dan alasannya.
2. Mengapa asumsi A2 (komitmen per-koneksi) penting bagi keamanan operasi?
3. Apa yang terjadi bila asumsi A4 salah?
4. Mengapa target "0 tulis saat tidak ada transisi" penting untuk F?
5. Siapa yang boleh mengakses kredensial tulis router?
