# 10. Checklist dan Risiko

> Daftar periksa sebelum instalasi, sebelum go-live, dan selama operasi; ditutup
> dengan daftar risiko dan pertanyaan terbuka yang akan dijawab pada tahap
> *Simulation Prototyping* dan pengujian lapangan.

---

## 1. Checklist pra-instalasi

- [ ] Router produksi MikroTik RB1100AHx4, RouterOS `7.22.2`, layanan
      **`api-ssl` (port `8729`)** aktif dan lulus uji `python collector.py --check`.
- [ ] Pemetaan antarmuka WAN terverifikasi: `FO` = `ether3-ISP-C`, `SL-A` =
      `ether1-ISP-A`, `SL-B` = `ether2-ISP-B`.
- [ ] Uji isolasi `/ping`: menonaktifkan satu jalur uji hanya menggagalkan
      `/ping count=1 interface=<wan>` pada jalur tersebut.
- [ ] Subnet/akses manajemen terpisah; firewall router membatasi port `8729`
      hanya dari IP kontroler / VPN manajemen (port `api` non-TLS `8728` mati).
- [ ] Server Controller: Ubuntu Server 22.04 LTS, Python 3.11.9, `librouteros
      ≥ 3.2`, `NumPy`, `SciPy`, `pandas`, dan NTP aktif (`Asia/Jayapura` / UTC).
- [ ] Target probe `M = 2` (`1.1.1.1` dan `8.8.8.8`) dapat dijangkau melalui
      ketiga antarmuka WAN.
- [ ] Berkas `config/site.yaml` lulus validasi C14: `Σ nominal_weight == 1`,
      atribut `srlg` lengkap (`G_FO`, `G_LEO`), tabel LLR sesuai Tabel 6,
      `h_min < h_max` (`h_max ≥ 60`), `ε_H > 0`, `ν_min > 0`.
- [ ] Kredensial `ctrl-ro` (`api, read, test`) dan `ctrl-rw` (`api, read,
      write, test` terbatas mangle PCC) tersimpan di `/etc/ctrl/ctrl.env`
      (izin `600`), tidak masuk repositori Git.
- [ ] Direktori penyimpanan JSONL (`data/`), `logs/collector.lock`,
      `state/runtime_state.json`, dan jadwal arsip harian `.jsonl.gz` aktif.
- [ ] Segmen uji `SW2` + klien uji QoS (`PC1`) serta lingkungan uji terkendali
      (`tc/netem` + `nftables` pada host kontroler) siap digunakan.

---

## 2. Checklist validasi arsitektur (sebelum go-live)

- [ ] Replay offline pada **19 sesi baseline (~106 jam efektif)** menghasilkan
      keputusan 100% deterministik dan kurva `E–U` konsisten dengan proposal.
- [ ] Verifikasi reset CUSUM: setiap transisi mereset **kedua** statistik `S↓`
      dan `S↑` ke `0`.
- [ ] Uji cabut/hentikan kontroler: data plane pelanggan 100% tetap jalan
      (*fail-static*); alarm muncul.
- [ ] Uji koneksi API-SSL ditolak / timeout (`TrapError` / socket error):
      backoff reconnect bekerja, tidak ada banjir log error, dan tidak memicu
      evakuasi palsu.
- [ ] Uji baca-balik mangle tidak cocok: rollback ke *last-known-good* + alarm
      `VERIFY_MISMATCH`.
- [ ] Uji semua jalur `DIEVAKUASI`: bobot kembali nominal + alarm
      `NOMINAL_FALLBACK`.
- [ ] Uji `remap_count` melampaui `remap_max_per_cycle`: ditahan/dipecah oleh C8.
- [ ] Uji `frozen` (tombol Pause): `write = 0`, sementara perekaman JSONL tetap
      berjalan.
- [ ] Uji restart di tengah siklus: `InstanceLock` bersih, `runtime_state.json`
      pulih tanpa lompatan status, dan sesi baru membuka berkas JSONL terpisah.
- [ ] Uji disk penuh (`STORE_FULL`): penulisan router berhenti (`FROZEN`).
- [ ] Uji mode bayangan (`ctrl-ro`): `B`, `C`, `D`, `E` dihitung serentak dari
      stream `/ping` yang sama dengan `write = 0`.
- [ ] Uji terkendali (`tc/netem`, Subbab 2.6.3): perilaku identik terverifikasi
      pada PCC RouterOS dan Linux `nftables` (`jhash`).

---

## 3. Checklist gerbang go-live

| Gerbang | Kriteria lulus | Penanggung jawab |
|---|---|---|
| G1 Replay offline | 19 sesi (~106 jam) deterministik; kalibrasi `q_0`, `β_0`, `ε_H` dikunci; `E/U/F` wajar | peneliti |
| G2 Uji terkendali | 3 pola gangguan (transien 15 s, *rain fade*, SRLG) + *headroom* sempit lulus di PCC & `nftables` | peneliti |
| G3 Mode bayangan | `write = 0` 100% selama ≥ 24 jam dengan akun `ctrl-ro`; pembanding berpasangan `B/C/E` tercatat utuh | peneliti + operator |
| G4 Aktif terbatas | `ctrl-rw` diaktifkan pada jendela sepi; baca-balik 100% cocok; uji rollback nominal tanpa memutus koneksi aktif | operator |
| G5 Aktif produksi | Stabil dalam **blok waktu seimbang A vs D** (Subbab 2.6.2); seluruh invarian bertahan | operator + peneliti |

**Aturan:** tidak ada gerbang yang boleh dilewati; setiap kelulusan dicatat
beserta waktu, `config_version`, dan persetujuan operator.

---

## 4. Checklist operasi harian / mingguan

**Harian**
- [ ] `GET /status`: mode sesuai jadwal blok (`A`/`D` atau `shadow`), status
      `FO`/`SL-A`/`SL-B` valid, koneksi API-SSL sehat.
- [ ] Cek `f_status_per_h` dan `f_slowloop_per_h` 24 jam terakhir.
- [ ] Tinjau record `incident` dan `error` (`suppressed_errors`).
- [ ] Pastikan disk `< 70%`, CPU router RB1100AHx4 normal, dan `coverage` kemarin
      memenuhi target.

**Mingguan**
- [ ] Uji pulih arsip `.jsonl.gz` pada mesin bersih dengan menjalankan replay.
- [ ] Tinjau `threshold_update`: pastikan `h↑/h↓` menyempit saat *headroom* jam
      sibuk menipis dan melebar saat jam sepi.
- [ ] Tinjau `decision_log`: cek apakah ada kelompok hash yang berosilasi.
- [ ] Verifikasi integritas konfigurasi (`config_version` + checksum SHA-256).

---

## 5. Daftar risiko

Skala: **D**ampak (1–5), **K**emungkinan (1–5), **R**isiko = D × K.

| # | Risiko | D | K | R | Mitigasi | Pemilik |
|---|---|---|---|---|---|---|
| R1 | Koneksi API-SSL putus saat transisi | 4 | 3 | 12 | *fail-static* data plane, retry backoff 3×, rollback *last-known-good*, alarm | operator |
| R2 | Pergeseran kalibrasi `q_0` / LLR akibat perubahan profil ISP | 3 | 4 | 12 | `q_0` diperbarui lewat kalibrasi berlabel berkala (bukan otomatis loop lambat), pantau laju alarm palsu | peneliti |
| R3 | Polling `/ping` atau `/ip/firewall/connection/print` membebani CPU router | 3 | 3 | 9 | `Δt ≈ 6 s` (6 paket/siklus), `connection_stock` hanya tiap `120 s`, pantau `/system/resource/print` | operator |
| R4 | Pola korelasi SRLG dua Starlink berubah (mis. saat cuaca cerah vs hujan ekstrem) | 2 | 2 | 4 | sudah terkonfirmasi empiris (`0,64`, `86×` peluang dasar); pantau terus lewat stratifikasi cuaca (Subbab 2.7.5) | peneliti |
| R5 | Lonjakan `F` (rekonfigurasi berlebihan) | 3 | 3 | 9 | asimetri adaptif, reset `S↓ & S↑`, `remap_max`, `write_rate_limit`, pemisahan laporan `F` status vs loop lambat | operator |
| R6 | Disk penuh / berkas JSONL terpotong | 4 | 2 | 8 | `InstanceLock`, status `FROZEN` bila tulis gagal, kompresi harian `.jsonl.gz` + salin cadangan | operator |
| R7 | Kebocoran kredensial `ctrl-rw` | 5 | 2 | 10 | pisah `ctrl-ro`/`ctrl-rw`, hak terbatas mangle PCC, batasi IP sumber, izin `600` | operator |
| R8 | `FO` jenuh saat kedua Starlink buruk pada jam sibuk (puncak 174 Mbps vs FO ≤ 82 Mbps) | 3 | 4 | 12 | ditangani langsung oleh `β(H)` pada Pers. (7)–(9) yang mengecilkan asimetri saat `H → 0`; dilaporkan sebagai trade-off `E–U` | peneliti |
| R9 | Perubahan konfigurasi tak tercatat saat eksperimen | 4 | 2 | 8 | `config_version` + hash SHA-256 pada JSONL + wajib `approved_by` | peneliti |
| R10 | Cakupan satu lokasi (3 WAN, RT/RW Net Desa Waeura) | 3 | 5 | 15 | dinyatakan jujur pada Batasan Masalah (Subbab 1.7); desain tetap berbasis konfigurasi dan independen merek | peneliti |

**Risiko tertinggi:** R10 (cakupan generalisasi satu lokasi). Ini dibatasi
secara eksplisit pada Subbab 1.7 dan dijawab melalui ketelitian rancangan
eksperimen (replay berpasangan, blok waktu seimbang, stratifikasi cuaca/beban/
*headroom*, serta verifikasi lintas aktuator PCC dan `nftables`).

---

## 6. Pertanyaan terbuka (diselesaikan pada *Simulation Prototyping* & pengujian)

| # | Pertanyaan | Mengapa penting | Cara menjawab |
|---|---|---|---|
| Q1 | Berapa `N` paling efektif untuk 3 jalur (`N = 3` eksisting vs `N = 6, 12`)? | memengaruhi kehalusan pembagian beban dan `remap_count` | uji sensitivitas `N` pada replay 19 sesi |
| Q2 | Apakah margin `bad_rtt_margin_ms = 30 ms` dan `p_1 = 0,25` optimal seragam untuk FO dan LEO, atau lebih baik berbeda per media? | profil RTT FO sangat stabil dibanding LEO | analisis sensitivitas & kalibrasi ulang pada replay 19 sesi |
| Q3 | Nilai `β_0` dan `ε_H` mana yang paling akurat menjaga titik lutut kurva `E–U` di seluruh strata *headroom*? | menentukan responsivitas asimetri pada Pers. (7)–(9) | kalibrasi & kunci di *Simulation Prototyping* sebelum fase aktif |
| Q4 | Seberapa besar perbedaan korelasi SRLG kedua Starlink antara kondisi hujan lebat dan cerah? | menguji konsistensi peta aksi pada strata cuaca (Subbab 2.7.5) | analisis stratifikasi cuaca atas data lapangan |
| Q5 | Apakah perlu `hold_time > 0` di samping reset `S↓ & S↑` saat fase aktif? | mencegah transisi balik terlalu cepat bila ada gangguan tak terduga | bandingkan `hold_time = 0` vs `1–2 Δt` pada replay |
| Q6 | Seberapa sering `/ip/firewall/connection/print` mengalami timeout pada jam puncak RT/RW Net? | memengaruhi fraksi `stale` pada loop lambat (`120 s`) | ukur tingkat keberhasilan & durasi eksekusi di mode bayangan |
| Q7 | Berapa ukuran efek praktis pada QoS klien (`delay`, `jitter`, `loss`, `throughput`) pada blok seimbang `A` vs `D`? | pembuktian empiris `H2` | pengukuran `PC1` pada blok waktu seimbang + uji statistik Tabel 9 |

---

## 7. Definisi "siap diuji" untuk arsitektur ini

1. Seluruh komponen C1–C14 memiliki implementasi teruji yang kompatibel dengan
   format JSONL `Kolektor_Baseline/collector.py`.
2. Seluruh 10 invarian (`00` §6) memiliki uji otomatis (unit & integrasi).
3. Replay offline deterministik lulus pada 19 sesi baseline (~106 jam) untuk
   seluruh skenario `A`–`E`.
4. Gerbang G1–G3 lulus dan terdokumentasi sebelum aktivasi `ctrl-rw`.
5. Setiap item pada `08` §6 memiliki pemilik dan jadwal verifikasi.

---

## Cek pemahaman

1. Mengapa pengujian "cabut/hentikan kontroler" wajib dilakukan sebelum aktivasi
   `ctrl-rw` di jaringan produksi?
2. Mengapa R8 (kejenuhan FO saat jam sibuk) bukan bug arsitektur, melainkan
   kondisi yang justru menguji efektivitas `β(H)`?
3. Mengapa Q3 (`β_0` dan `ε_H`) harus dikunci pada tahap *Simulation
   Prototyping* sebelum fase aktif dimulai?
4. Mengapa R10 tidak bisa dihilangkan melalui kode, melainkan harus dijawab
   lewat desain metodologi penelitian?
