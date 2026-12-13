# 02. Topologi Fisik dan Jalur

> Peta perangkat, kabel, pemetaan port WAN eksisting, dan **grup risiko bersama
> (SRLG)**. Pemetaan antarmuka mengikuti konfigurasi router produksi pada Tabel 2,
> Subbab 2.5.1, Lampiran 2 `proposal_baru.docx`, serta `Kolektor_Baseline/collector.py`.

---

## 1. Diagram perangkat

```
                          ┌──────────────── INTERNET ────────────────┐
                          │                                          │
         ┌────────────────┴───┐   ┌──────────────────┐   ┌───────────┴───────┐
         │ Starlink A (LEO)   │   │ Starlink B (LEO) │   │ IndiHome (FO)     │
         │ Dish + Router      │   │ Dish + Router    │   │ Modem ZTE / ONT   │
         │ (WAN2 · SL-A)      │   │ (WAN3 · SL-B)    │   │ (WAN1 · FO)       │
         └────────┬───────────┘   └────────┬─────────┘   └─────────┬─────────┘
                  │ ether1-ISP-A           │ ether2-ISP-B          │ ether3-ISP-C
                  ▼                        ▼                       ▼
         ┌───────────────────────────────────────────────────────────────────┐
         │             MikroTik RB1100AHx4 — Router produksi (R1)            │
         │   RouterOS 7.22.2 · PCC + mangle (routing-mark) + NAT/conntrack   │
         │   eksekusi /ping per antarmuka WAN (M = 2: 1.1.1.1 & 8.8.8.8)     │
         └────────┬──────────────────────────────────────────┬───────────────┘
                  │ port LAN                                 │ port manajemen
                  ▼                                          ▼
         ┌───────────────────┐                      ┌────────────────────────┐
         │ Switch Client     │                      │ LAN / VLAN Manajemen   │
         │ (24 port, SW1)    │                      │ (RouterOS API-SSL:8729)│
         └───┬───────────┬───┘                      └───────────┬────────────┘
             │           │                                      ▼
             ▼           ▼                          ┌────────────────────────┐
      ┌────────────┐ ┌────────────────┐             │ Server Kontroler (K1)  │
      │ Pelanggan  │ │ Switch Uji     │             │ Mini-PC / Raspberry Pi │
      │ RT/RW Net  │ │ (5–8 port, SW2)│             │ Ubuntu 22.04 · Python  │
      └────────────┘ └───────┬────────┘             │ 3.11.9 · librouteros   │
                             ▼                      │ (+ nftables & tc/netem │
                     ┌────────────────┐             │  utk uji terkendali)   │
                     │ Laptop/PC Uji  │             └────────────────────────┘
                     │ QoS (PC1)      │
                     └────────────────┘
```

**Sumber rujukan:** `proposal_baru.docx` (Tabel 2, Tabel 3, Subbab 2.5.1,
Gambar 8, Lampiran 2) dan `Kolektor_Baseline/collector.py`.

---

## 2. Tabel perangkat (selaras Tabel 2 proposal)

| ID | Perangkat | Spesifikasi / Model | Peran & Antarmuka | Catatan |
|---|---|---|---|---|
| R1 | Router MikroTik | RB1100AHx4, ARM | Router produksi; eksekutor PCC (`ether1-ISP-A`, `ether2-ISP-B`, `ether3-ISP-C` untuk WAN; LAN ke SW1; port manajemen ke K1) | RouterOS `7.22.2` (stable); layanan `api-ssl` port 8729 aktif |
| M1 | Modem/ONT Fiber Optic | Modem ZTE / OLT (4 port LAN) | Terminasi **WAN1 (`FO`)** → **`ether3-ISP-C`** | Port LAN cadangan opsional untuk pengujian terisolasi |
| S1 | Terminal Starlink A | Standard / Gen 4 / Residensial (2 port LAN) | Terminasi **WAN2 (`SL-A`)** → **`ether1-ISP-A`** | Mode bypass bila diaktifkan |
| S2 | Terminal Starlink B | Standard / Gen 4 / Residensial | Terminasi **WAN3 (`SL-B`)** → **`ether2-ISP-B`** | Mode bypass bila diaktifkan |
| K1 | Server Controller | Mini-PC / Raspberry Pi (min. CPU 4-core, RAM 4 GB, disk 32 GB) | Menjalankan L2–L5: pemicu `/ping` via API-SSL, CUSUM, ambang adaptif, peta aksi, kuantisasi, store JSONL; juga host `nftables` & `tc/netem` untuk uji terkendali | Ubuntu Server 22.04 LTS, Python 3.11.9, `librouteros ≥ 3.2`; tidak berada di jalur data produksi |
| SW1 | Switch Client | 24 port switch | Distribusi jaringan LAN ke perangkat pelanggan RT/RW Net | Terhubung ke port LAN R1 |
| SW2 | Switch Uji | Unmanaged Gigabit Switch 5–8 port | Segmen LAN uji terpisah untuk klien pengukuran QoS | Terhubung ke SW1 / port uji |
| PC1 | Laptop/PC Pengujian | Acer Aspire Go 14 (Intel Core Ultra 5) | Klien uji & alat ukur QoS (`ping`, `iperf3`, `speedtest-cli`, Wireshark) | Ditempatkan di segmen uji SW2 |

---

## 3. Penomoran dan peran antarmuka (contoh penempatan)

> Alamat IP manajemen di bawah adalah **contoh**; sesuaikan dengan pengalamatan
> jaringan produksi dan simpan di `config/site.yaml` (lihat `06`). Nama
> antarmuka WAN (`ether1-ISP-A`, `ether2-ISP-B`, `ether3-ISP-C`) adalah nama
> **aktual** pada router produksi (Tabel 2 & `collector.py`).

| Antarmuka | Link ID | Peran | Alamat / Gateway |
|---|---|---|---|
| R1 `ether3-ISP-C` | `FO` (`WAN1`) | WAN1 Fiber Optic (IndiHome) | PPPoE / DHCP dari ONT M1 |
| R1 `ether1-ISP-A` | `SL-A` (`WAN2`) | WAN2 Starlink A (LEO) | DHCP / gateway terminal S1 |
| R1 `ether2-ISP-B` | `SL-B` (`WAN3`) | WAN3 Starlink B (LEO) | DHCP / gateway terminal S2 |
| R1 port LAN | — | LAN pelanggan → SW1 | subnet LAN pelanggan eksisting |
| R1 port mgmt | — | Manajemen RouterOS API-SSL (`:8729`) | `<ip-router-mgmt>` (contoh `10.99.0.2/24`) |
| K1 `eth0` | — | Akses manajemen ke R1 & dashboard LAN | `<ip-kontroler-mgmt>` (contoh `10.99.0.10/24`) |

**Mekanisme probe aktual (tanpa NIC kedua / tanpa VLAN probe):**
Kontroler tidak menyisipkan perangkat atau NIC kedua pada jalur data produksi.
Melalui koneksi RouterOS API-SSL pada port manajemen, kontroler memerintahkan
router menjalankan `/ping address=<target> count=1 interface=<wan>` secara
berurutan untuk ketiga antarmuka WAN (`ether1-ISP-A`, `ether2-ISP-B`,
`ether3-ISP-C`) ke `M = 2` target publik (`1.1.1.1` dan `8.8.8.8`). Parameter
`interface=<wan>` memastikan setiap paket uji keluar tepat melalui jalur WAN
yang diukur tanpa memerlukan *source-based policy routing* terpisah dari host
kontroler. Validasi fisik dilakukan dengan memutus satu jalur uji dan
memastikan hanya probe pada antarmuka jalur tersebut yang gagal.

---

## 4. Grup risiko bersama (SRLG)

Definisi grup risiko bersifat eksplisit dan wajib ada pada konfigurasi.

| Link ID | Antarmuka Router | Media | ISP | Grup SRLG | Sumber risiko bersama |
|---|---|---|---|---|---|
| `FO` (`WAN1`) | `ether3-ISP-C` | Fiber Optic | IndiHome | `G_FO` | gangguan kabel/OLT/oversubscription terestrial |
| `SL-A` (`WAN2`) | `ether1-ISP-A` | LEO | Starlink A | `G_LEO` | hujan (*rain fade*), obstruksi langit lokal, konstelasi & handover 15 detik |
| `SL-B` (`WAN3`) | `ether2-ISP-B` | LEO | Starlink B | `G_LEO` | hujan (*rain fade*), obstruksi langit lokal, konstelasi & handover 15 detik |

**Bukti empiris studi pendahuluan (`proposal_baru.docx` Subbab 1.1):**
Pada empat dari lima sesi awal (sekitar 45 jam efektif; diperluas menjadi 19
sesi / ~106 jam efektif), peluang `SL-B` ikut buruk pada siklus yang sama ketika
`SL-A` buruk mencapai **0,57–0,78** (gabungan **0,64**, sekitar **86 kali**
peluang dasarnya). Sebaliknya, `FO` juga memiliki episode degradasi sendiri
(pada sesi 17–18 November, 57% siklus buruk justru berasal dari `FO`).

**Konsekuensi pada peta aksi (Subbab 2.5.5):**

```
Jika SL-A (WAN2) DIEVAKUASI (FO SEHAT):
    porsi SL-A  →  FO (WAN1)              # bukan ke SL-B (satu SRLG G_LEO)
Jika SL-B (WAN3) DIEVAKUASI (FO SEHAT):
    porsi SL-B  →  FO (WAN1)              # bukan ke SL-A (satu SRLG G_LEO)
Jika FO (WAN1) DIEVAKUASI:
    porsi FO    →  SL-A dan SL-B proporsional bobot nominal jalur LEO yang SEHAT
Jika FO dan salah satu LEO DIEVAKUASI:
    semua beban →  satu jalur LEO tersisa yang masih SEHAT (kandidat lintas-SRLG kosong)
Jika semua jalur DIEVAKUASI:
    bobot       =  bobot nominal w_0      # tidak ada alternatif yang lebih baik
```

> Catatan: bila kelak salah satu jalur LEO menggunakan operator/konstelasi atau
> lokasi geografis berbeda, grup SRLG dapat dipecah di konfigurasi tanpa
> mengubah kode. `Config manager` (C14) menolak konfigurasi jalur tanpa atribut
> `srlg`.

---

## 5. Kapasitas, beban teramati, dan rasio nominal

**Fakta beban studi pendahuluan (`proposal_baru.docx` Subbab 1.1):**
Rerata beban total ketiga WAN mencapai **110 Mbps** pada malam 25 November 2026
dengan puncak hingga **174 Mbps**, sedangkan throughput tertinggi yang pernah
teramati pada jalur `FO` adalah **82 Mbps**. Artinya, `FO` tidak dapat
menampung seluruh beban pelanggan sendirian pada jam sibuk, sehingga pembagian
beban lintas tiga WAN tetap diperlukan dan asimetri ambang harus mengecil saat
*headroom* menipis.

**Konfigurasi nominal eksisting (`N = 3`, rasio `1:1:1`, Subbab 2.5.5 & Tabel 8):**

| Link ID | Antarmuka | Bobot nominal `w_0` | Kelompok PCC (`N = 3`) | Contoh halus (`N = 12`, rasio 1:1:1) |
|---|---|---|---|---|
| `FO` (`WAN1`) | `ether3-ISP-C` | `1/3` (0,333) | 1 kelompok (`3/0`) | 4 bucket (`0..3`) |
| `SL-A` (`WAN2`) | `ether1-ISP-A` | `1/3` (0,333) | 1 kelompok (`3/1`) | 4 bucket (`4..7`) |
| `SL-B` (`WAN3`) | `ether2-ISP-B` | `1/3` (0,333) | 1 kelompok (`3/2`) | 4 bucket (`8..11`) |

- Rasio nominal `1:1:1` merupakan konfigurasi eksisting lokasi penelitian (dan
  digunakan sebagai baseline Skenario A maupun contoh pada Subbab 2.5.5 dengan
  `N = 3`: `per-connection-classifier 3/0, 3/1, 3/2`).
- Apabila operator menggunakan bobot nominal proporsional kapasitas terukur
  (mis. kapasitas efektif `c_FO`, `c_SLA`, `c_SLB`) dengan `N` lebih besar
  (mis. `N = 12`), kuantisasi `n_i = Q_N(w_i)` wajib memakai metode **sisa
  terbesar (Hamilton/largest-remainder)** dengan aturan *tie-break* deterministik
  (prioritas grup `G_FO` lalu urutan `link_id`) agar `Σ n_i = N` selalu simetris
  dan dapat direproduksi.

---

## 6. Titik injeksi gangguan (untuk pengujian terkendali, Subbab 2.6.3)

| Pola gangguan | Alat | Lokasi | Tujuan pengujian |
|---|---|---|---|
| Transien periodik 15 s (khas Starlink) | `tc netem` + skrip periodik | K1 (jalur probe / segmen uji) | menguji penolakan transien & laju alarm palsu |
| Degradasi lambat (*rain fade*) | `tc netem loss/delay` bertahap | K1 (jalur probe / segmen uji) | mengukur tunda evakuasi, tunda pemulihan, dan `E` |
| Degradasi serentak dua Starlink (SRLG) | `tc netem` paralel / cabut uplink cadangan | K1 / port cadangan saat jendela sepi | memverifikasi peta aksi SRLG ke FO |
| Kelangkaan kapasitas (*headroom* sempit) | antrean pembatas (*token bucket / tbf*) | jalur pengukuran di segmen uji | memverifikasi asimetri `h↑/h↓` mengecil saat `H` menipis |
| Perbandingan dua aktuator | PCC RouterOS vs Linux `nftables` (`jhash`) | segmen uji / host K1 | membuktikan independensi terhadap merek perangkat |

**Aturan etika:** injeksi gangguan **tidak pernah** dilakukan pada jalur trafik
pelanggan aktif. Seluruh pengujian terkendali dijalankan pada jalur probe /
segmen uji di jendela waktu sepi dengan persetujuan operator.

---

## 7. Alur paket saat normal dan saat evakuasi

**Contoh `N = 3` (rasio nominal 1:1:1, selaras Subbab 2.5.5):**

Normal (semua `SEHAT`):
```
klien → R1 conntrack → PCC (3/0) → routing-mark to-FO   → ether3-ISP-C (FO)
                     → PCC (3/1) → routing-mark to-SL-A → ether1-ISP-A (SL-A)
                     → PCC (3/2) → routing-mark to-SL-B → ether2-ISP-B (SL-B)
```

Saat `SL-A` (`WAN2`) berstatus `DIEVAKUASI` (`FO` dan `SL-B` `SEHAT`):
```
PCC (3/0) → routing-mark to-FO   (tetap)
PCC (3/1) → routing-mark to-FO   (berubah: dialihkan dari SL-A ke FO, sadar SRLG)
PCC (3/2) → routing-mark to-SL-B (tetap)
```

Hanya **1 aturan mangle** (`3/1`) yang diubah `new-routing-mark`-nya. Koneksi
lama yang sudah terikat ke `SL-A` **tidak dipindah** (terjaga oleh NAT/conntrack).
Hanya koneksi baru yang jatuh pada kelompok `3/1` dialihkan ke `FO`. (Pada
`N = 12` dengan rasio `1:1:1`, bucket `4..7` milik `SL-A` dialihkan ke `FO`,
sedangkan `0..3` tetap di `FO` dan `8..11` tetap di `SL-B`.)

---

## 8. Titik kegagalan fisik dan respons arsitektur

| Titik gagal | Dampak | Respons arsitektur |
|---|---|---|
| K1 (kontroler) mati | deteksi & loop lambat berhenti | data plane tetap jalan dengan peta terakhir (*fail-static*); alarm operator |
| Jalur manajemen R1–K1 putus | koneksi API-SSL terputus | router teruskan peta terakhir; K1 backoff reconnect (2→60 s, seperti `collector.py`) |
| R1 reboot | PCC kembali ke konfigurasi startup | startup router memuat peta nominal `1:1:1`; saat pulih, K1 rekonsiliasi |
| M1 (`FO`, `ether3-ISP-C`) degradasi/putus | probe `FO` gagal | evakuasi `FO` → `SL-A` & `SL-B` proporsional |
| S1/S2 (`SL-A`/`SL-B`) outage | probe LEO gagal | evakuasi ke `FO`; bila beban puncak mendekati kapasitas `FO`, `H` mengecil → asimetri otomatis mengecil |

---

## Cek pemahaman

1. Antarmuka router mana yang terhubung ke FO, Starlink A, dan Starlink B pada
   konfigurasi router eksisting?
2. Mengapa arsitektur aktual memerintahkan router menjalankan `/ping` per
   antarmuka WAN via API-SSL, bukan memasang NIC probe kedua pada kontroler?
3. Mengapa fakta puncak beban 174 Mbps vs kapasitas teramati FO 82 Mbps penting
   bagi perancangan ambang adaptif?
4. Berapa aturan mangle PCC yang berubah pada `N = 3` ketika `SL-A` dievakuasi,
   dan field apa yang diubah di RouterOS?
5. Apa yang terjadi pada koneksi pelanggan yang sedang berjalan di `SL-A` ketika
   kelompok `3/1` dialihkan ke `FO`?
