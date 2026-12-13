# 07. Deployment, Operasional, dan Keamanan

> Arsitektur yang baik harus bisa dipasang, dioperasikan, dan **dibatalkan dengan
> aman** tanpa menyentuh jalur data pelanggan. File ini menetapkan topologi
> deployment berbasis RouterOS API-SSL, tahapan rollout NDLC, keamanan akun
> `ctrl-ro`/`ctrl-rw`, serta runbook singkat.

---

## 1. Topologi deployment

![Topologi deployment](diagram/05_deployment.png)

```
┌────────────────────────────── LAN MANAJEMEN (VLAN 99) ──────────────────────────────┐
│                                                                                     │
│  ┌──────────────────────┐   API-SSL :8729    ┌───────────────────────────────────┐  │
│  │ Router produksi (R1) │◀──────────────────▶│ Server kontroler (K1)             │  │
│  │ RB1100AHx4           │  librouteros:      │ Ubuntu 22.04 · Python 3.11.9      │  │
│  │ <ip-router-mgmt>     │  • /ping per WAN   │ <ip-kontroler-mgmt>               │  │
│  │                      │  • /print (ro)     │                                   │  │
│  │ WAN1: ether3-ISP-C   │  • /mangle/set(rw) │  systemd:                         │  │
│  │ WAN2: ether1-ISP-A   │                    │   • ctrl-fast.service (Δt≈6 s)    │  │
│  │ WAN3: ether2-ISP-B   │                    │   • ctrl-slow.timer   (120 s)     │  │
│  └──────────┬───────────┘                    │   • ctrl-api.service  (:8080 LAN) │  │
│             │                                │   • ctrl-audit.timer  (5 menit)   │  │
│             │ LAN pelanggan                  │   • ctrl-archive.timer (harian)   │  │
│             ▼                                └────────────────┬──────────────────┘  │
│  ┌──────────────────────┐                                     │ HTTP :8080 (LAN)    │
│  │ Switch Client (SW1)  │                                     ▼                     │
│  │ ──▶ Pelanggan        │                    ┌───────────────────────────────────┐  │
│  │ ──▶ Switch Uji (SW2) │                    │ Operator (browser LAN / VPN)      │  │
│  │     ──▶ Klien QoS    │                    └───────────────────────────────────┘  │
│  └──────────────────────┘                                                           │
└─────────────────────────────────────────────────────────────────────────────────────┘
```

**Prinsip deploy:**

- Kontroler berada di **LAN manajemen** (satu port manajemen), **bukan** di
  jalur data pelanggan dan tanpa NIC/VLAN probe tambahan.
- Layanan `api-ssl` (port `8729`) pada router dibatasi hanya menerima koneksi
  dari subnet manajemen (atau VPN manajemen terotentikasi).
- Layanan REST API / `www-ssl` tidak dipakai untuk kontroler (sesuai temuan
  pra-penelitian pada Subbab 2.3.1 & Tabel 3).

---

## 2. Unit layanan (`systemd`)

| Unit | Tipe | Isi | Jadwal / Restart |
|---|---|---|---|
| `ctrl-fast.service` | long-running | loop cepat (C1–C9, `/ping` via API-SSL, `Δt ≈ 6 s`, lock `collector.lock`) | `always`, `RestartSec=3` |
| `ctrl-api.service` | long-running | Ops API + dashboard LAN (C13) | `always` |
| `ctrl-slow.timer` + `.service` | timer | loop lambat (C11, C5: `connection_stock`, Hukum Little `L = K/λ`, `H(t)`, `h↓/h↑`) | tiap **120 s (2 menit)** |
| `ctrl-audit.timer` + `.service` | timer | indeks analitik + agregat `E/U/F` (C12) | tiap 5 menit |
| `ctrl-archive.timer` + `.service` | timer | kompresi `.jsonl.gz` sesi selesai + salin cadangan checkpoint & indeks | harian |

Contoh `ctrl-fast.service`:

```ini
[Unit]
Description=Multi-WAN Adaptive PCC Controller (Fast Loop)
After=network-online.target
Wants=network-online.target

[Service]
Type=simple
User=ctrl
WorkingDirectory=/opt/ctrl
EnvironmentFile=/etc/ctrl/ctrl.env
ExecStart=/opt/ctrl/venv/bin/python -m ctrl.fast --config /opt/ctrl/config/site.yaml
Restart=always
RestartSec=3
MemoryMax=512M
NoNewPrivileges=true
ProtectSystem=strict
ReadWritePaths=/opt/ctrl/data /opt/ctrl/logs /opt/ctrl/state

[Install]
WantedBy=multi-user.target
```

**Catatan keamanan `systemd`:** `NoNewPrivileges`, `ProtectSystem=strict`, dan
`ReadWritePaths` dibatasi ketat pada direktori `data`, `logs`, dan `state`.

---

## 3. Tahapan rollout (selaras NDLC Subbab 2.3.1–2.3.5)

```
Analysis ──▶ Design ──▶ Replay Offline ──▶ Mode Bayangan ──▶ Fase Aktif Bertahap
 (baseline   (model     (19 sesi / ~106 j   (ctrl-ro,         (ctrl-rw, blok
  JSONL)      & ADR)     + uji terkendali)   write = 0)        seimbang A vs D)
```

| Tahap | Aktivitas | Akun RouterOS | Kriteria lulus |
|---|---|---|---|
| **Replay offline** | Kalibrasi `q_0` & jalankan skenario A–E pada rekaman baseline **19 sesi (~106 jam efektif)** + uji terkendali (`tc/netem`, `nftables`) | tidak terhubung (`null`) | keputusan 100% deterministik; `E/U/F` & kurva `E–U` terverifikasi; verifikasi kedua aktuator lulus |
| **Mode bayangan (*shadow*)** | D berjalan real-time dari stream `/ping` produksi tanpa menulis; pembanding B/C/E dihitung serentak | `ctrl-ro` (`read-only`) | `write = 0` 100% selama ≥ 24 jam; keputusan sesuai replay; koneksi API-SSL stabil |
| **Aktif terbatas** | Aktifkan `ctrl-rw` pada jendela sepi; uji verifikasi baca-balik & tombol rollback | `ctrl-rw` (terbatas mangle PCC) | baca-balik 100% cocok; tidak ada lonjakan loss/putus koneksi aktif |
| **Aktif produksi (blok seimbang)** | Jalankan skenario **A** (PCC statis 1:1:1) dan **D** (usulan) bergantian dalam **blok waktu seimbang** (Subbab 2.6.2) | `ctrl-rw` | seluruh invarian terjaga; data berimbang jam sibuk/normal & cuaca terkumpul untuk uji `H1`/`H2` |

Setiap tahap memiliki **gerbang persetujuan** operator; tidak ada lompatan
tahap.

---

## 4. Strategi rollback

| Pemicu | Rollback ke | Mekanisme |
|---|---|---|
| Operator menekan tombol Rollback | peta nominal (`1:1:1`) | `POST /control/rollback` → C8 → C9 (`/ip/firewall/mangle/set`) |
| Galat API-SSL berulang (3×) | *last-known-good* | otomatis oleh C9 + status `DEGRADED` |
| Verifikasi baca-balik tidak cocok | peta sebelumnya (*last-known-good*) | otomatis oleh C9 + alarm `VERIFY_MISMATCH` |
| Keluhan QoS pelanggan / alarm anomali | peta nominal (`1:1:1`) | manual oleh operator (saklar pembatalan seketika) |
| Kontroler mati / crash | **peta terakhir di router** | *fail-static* (tidak ada perintah tulis; data plane tetap jalan) |
| Disk penuh (`STORE_FULL`) | tahan pada peta terakhir | status `FROZEN` (0 tulis sampai ruang disk tersedia) |

**Aturan emas:** rollback **tidak pernah** memutus koneksi pelanggan yang sedang
aktif; perubahan `new-routing-mark` hanya berlaku bagi koneksi baru berkat
tambatan NAT/conntrack.

---

## 5. Keamanan

### 5.1 Akun dan prinsip hak minimum

| Akun | Digunakan oleh | Kebijakan (*policy*) RouterOS / OS | Pembatasan |
|---|---|---|---|
| `ctrl-ro` (RouterOS) | C2 (`/ping`), C11 (`/print`), mode bayangan | `api`, `read`, `test` | tanpa `write`; dibatasi alamat sumber IP kontroler (`address`) |
| `ctrl-rw` (RouterOS) | C9 (fase aktif saja) | `api`, `read`, `write`, `test` (grup khusus terbatas pada mangle PCC) | dibatasi alamat sumber IP kontroler; hanya diaktifkan setelah lulus gerbang *shadow* |
| `ctrl` (Ubuntu OS) | semua layanan `systemd` | pengguna non-root tanpa `sudo` | akses tulis hanya ke `/opt/ctrl/{data,logs,state}` |
| Operator | C13 dashboard | token autentikasi sesi | hanya dari LAN manajemen / VPN |

Kredensial disimpan pada `/etc/ctrl/ctrl.env` (izin `600`, pemilik `ctrl:ctrl`),
**tidak pernah** masuk repositori Git.

### 5.2 Pengamanan jaringan

- Layanan RouterOS `api-ssl` (port `8729`) hanya diizinkan dari subnet manajemen
  melalui aturan firewall `input` dan kolom `address` pada `/ip/service`.
- Layanan `api` (non-TLS port 8728), `telnet`, dan `ftp` dinonaktifkan.
- Dashboard (`:8080`) hanya terikat pada antarmuka LAN manajemen; akses jarak
  jauh wajib melewati VPN terenkripsi, bukan *port forwarding* terbuka.
- Apabila RouterOS menggunakan sertifikat self-signed (atau ADH sebagaimana
  `collector.py` pada tahap baseline), sangat dianjurkan memasang sertifikat TLS
  lokal pada router dan memverifikasi CA di fase aktif produksi.

### 5.3 Integritas rekaman dan keputusan

- Berkas JSONL bersifat *append-only* per sesi dengan `InstanceLock`
  (`collector.lock`) dan mode eksklusif `x`.
- Setiap record `decision_log` memuat `config_version` dan `threshold_version`.
- Perubahan `site.yaml` saat `mode = active` memerlukan `confirm_token` dan
  mencatat `approved_by`.

### 5.4 Ancaman dan mitigasi

| Ancaman | Dampak | Mitigasi |
|---|---|---|
| Kebocoran kredensial `ctrl-rw` | pihak tak sah mengubah aturan mangle | pemisahan `ctrl-ro`/`ctrl-rw`, batasan IP sumber, izin `600`, rotasi berkala |
| Eksekusi ganda kolektor/kontroler | baris JSONL rusak & perintah tulis bertabrakan | `InstanceLock` (`logs/collector.lock`) |
| Kontroler disusupi | keputusan palsu ke router | isolasi LAN manajemen, `ProtectSystem=strict`, non-root |
| Korupsi / kehilangan data penelitian | klaim hipotesis tidak dapat diaudit | arsip harian `.jsonl.gz` ke penyimpanan terpisah + hash SHA-256 |
| Serangan ke dashboard | pengambilalihan pause/rollback | LAN/VPN-only, autentikasi token, rate limit |

---

## 6. Runbook singkat

### 6.1 Pemeriksaan harian (5 menit)

1. Periksa `GET /status`: pastikan ketiga jalur (`FO`, `SL-A`, `SL-B`) berstatus
   valid, mode sesuai jadwal blok (`A`/`D` atau `shadow`), dan koneksi API-SSL
   sehat.
2. Cek `write_count` dan `f_status_per_h` 24 jam terakhir (pastikan tidak ada
   badai tulis).
3. Tinjau record `incident` baru, `suppressed_errors`, dan `coverage` kemarin.
4. Pastikan penggunaan disk `< 70%` dan CPU router RB1100AHx4 normal.

### 6.2 Jika frekuensi perubahan status (`F`) melonjak

1. Periksa `decision_log` 1 jam terakhir: apakah pemicunya `STATUS_TRANSITION`
   atau `SLOW_LOOP_WEIGHT`?
2. Periksa `threshold_update`: apakah `H(t)` sedang sangat sempit sehingga
   `h↓/h↑` menyempit, atau `stale = true`?
3. Periksa record `probe`: apakah kedua target (`1.1.1.1` & `8.8.8.8`) buruk
   serentak (`y = 11`) atau ada gangguan sisi router/manajemen?
4. Jika kondisi produksi terganggu, tekan **Pause** atau **Rollback ke nominal**
   dan catat kejadian pada `incident` agar segmen eksperimen tetap bersih.

### 6.3 Jika kontroler mati

1. Data plane pelanggan tetap berjalan pada peta terakhir (*fail-static*).
2. Jalankan ulang `ctrl-fast.service`; pastikan `collector.lock` basi dibersihkan
   otomatis dan `runtime_state.json` dipulihkan.
3. Jika checkpoint tidak tersedia → sistem mulai dari `TIDAK_DIKETAHUI` pada
   mode `shadow` sampai `k` siklus valid.
4. Catat durasi *downtime* sebagai `incident`.

### 6.4 Jika router di-reboot

1. Router memuat konfigurasi startup (wajib menyimpan rasio nominal `1:1:1`).
2. Setelah API-SSL kembali terhubung, C9 membaca `/ip/firewall/mangle/print`
   dan merekonsiliasi dengan `bucket_map` terakhir di kontroler.
3. Pada mode aktif, sinkronkan bila status jalur masih menuntut evakuasi; pada
   mode bayangan, cukup catat rekonsiliasi.

---

## 7. Backup dan pemulihan

| Objek | Frekuensi | Metode | Uji pulih |
|---|---|---|---|
| Berkas JSONL sesi | harian (otomatis) | kompresi `.jsonl.gz` + salin ke media/host cadangan + checksum SHA-256 | mingguan (uji replay) |
| Checkpoint & indeks analitik | harian | salin atomik `runtime_state.json` + rebuild indeks dari JSONL | bulanan |
| Konfigurasi `site.yaml` | setiap perubahan | Git (tanpa kredensial) + record `config_version` | setiap apply |
| Konfigurasi RouterOS | sebelum/sesudah fase rollout | `/export file=backup-pcc` | sebelum go-live |

**Uji pulih wajib:** sebelum go-live, muat ulang berkas arsip `.jsonl.gz` pada
mesin bersih dan jalankan replay; hasil keputusan harus 100% identik.

---

## 8. Kepatuhan dan etika operasi

- Tidak ada injeksi gangguan (`tc/netem` atau cabut uplink) pada jalur trafik
  pelanggan aktif; seluruh uji terkendali dijalankan pada segmen uji / jendela
  sepi.
- Pelanggan tidak boleh mengalami pemutusan koneksi aktif akibat perubahan
  kebijakan (dijaga oleh komitmen per-koneksi NAT/conntrack).
- Data penelitian dibatasi pada metadata koneksi agregat (`total`, `by_mark`,
  counter mangle, metrik QoS uji) — bukan isi paket (*payload*) pelanggan.

---

## Cek pemahaman

1. Mengapa akun `ctrl-ro` membutuhkan kebijakan `test` di samping `api` dan
   `read` pada RouterOS?
2. Mengapa arsitektur deployment tidak memerlukan VLAN probe terpisah?
3. Apa perbedaan peran `ctrl-ro` dan `ctrl-rw` pada tahapan rollout NDLC?
4. Mengapa jadwal `ctrl-slow.timer` ditetapkan 120 detik dan bukan 10 detik?
5. Bagaimana cara memverifikasi integritas backup berkas JSONL sebelum fase
   aktif dimulai?
