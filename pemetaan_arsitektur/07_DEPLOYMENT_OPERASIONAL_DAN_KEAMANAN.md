# 07. Deployment, Operasional, dan Keamanan

> Arsitektur yang baik harus bisa dipasang, dioperasikan, dan **dibatalkan dengan
> aman**. File ini menetapkan jalur rollout dan runbook singkat.

---

## 1. Topologi deployment

![Topologi deployment](diagram/05_deployment.png)

```
┌────────────────────────────── LAN MANAJEMEN (VLAN 99) ──────────────────────────────┐
│                                                                                     │
│  ┌──────────────────┐    HTTPS 443     ┌───────────────────────────┐                │
│  │ Router produksi  │◀────────────────▶│ Server kontroler          │                │
│  │ 10.99.0.2        │   REST (baca/    │ 10.99.0.10                │                │
│  │                  │    tulis)        │                           │                │
│  └────────┬─────────┘                  │  systemd:                  │                │
│           │                            │   • ctrl-fast.service      │                │
│           │ probe VLAN 97              │   • ctrl-slow.timer        │                │
│           │                            │   • ctrl-api.service       │                │
│           └────────────────────────────│   • ctrl-audit.timer       │                │
│                                        └────────────┬──────────────┘                │
│                                                     │ HTTP 8080 (LAN)               │
│                                        ┌────────────▼──────────────┐                │
│                                        │ Operator (browser)        │                │
│                                        └───────────────────────────┘                │
└─────────────────────────────────────────────────────────────────────────────────────┘
```

**Prinsip deploy:**

- Kontroler berada di **LAN manajemen**, bukan di jalur data pelanggan.
- Port REST router dibatasi: hanya subnet manajemen.
- Probe memakai VLAN/antarmuka terpisah agar dapat dirutekan per jalur.

---

## 2. Unit layanan (systemd)

| Unit | Tipe | Isi | Restart |
|---|---|---|---|
| `ctrl-fast.service` | long-running | loop cepat (C1–C9) | `always`, delay 3 s |
| `ctrl-api.service` | long-running | API + dashboard (C13) | `always` |
| `ctrl-slow.timer` + `ctrl-slow.service` | timer | loop lambat (C11, C5) | tiap 60 s |
| `ctrl-audit.timer` + `ctrl-audit.service` | timer | audit & agregat (C12) | tiap 5 menit |
| `ctrl-backup.timer` | timer | `VACUUM INTO` harian | harian |

Contoh `ctrl-fast.service`:

```ini
[Unit]
Description=Controller fast loop
After=network-online.target
Wants=network-online.target

[Service]
Type=simple
User=ctrl
WorkingDirectory=/opt/ctrl
EnvironmentFile=/etc/ctrl/ctrl.env
ExecStart=/opt/ctrl/venv/bin/python -m ctrl.fast
Restart=always
RestartSec=3
MemoryMax=512M
NoNewPrivileges=true
ProtectSystem=strict
ReadWritePaths=/opt/ctrl/data

[Install]
WantedBy=multi-user.target
```

**Catatan keamanan systemd:** `NoNewPrivileges`, `ProtectSystem=strict`, dan
`ReadWritePaths` dibatasi ke folder data.

---

## 3. Tahapan rollout (NDLC)

```
Analysis ──▶ Design ──▶ Simulation/Replay ──▶ Gateway uji ──▶ Shadow ──▶ Aktif
                            (offline)          (paralel)      (produksi)  (produksi)
```

| Tahap | Aktivitas | Kriteria lulus |
|---|---|---|
| **Replay** | Jalankan rekaman 10 jam pada kebijakan D; bandingkan dengan hasil asli | keputusan identik; E/U/F masuk akal |
| **Gateway uji** | B dan C berjalan paralel dengan D pada jalur sama | tidak ada gangguan ke klien produksi |
| **Shadow** | D menghitung & mencatat, **tidak menulis** | `write=0` 100%; prediksi transisi tercatat |
| **Aktif terbatas** | Tulis hanya saat `headroom` cukup, batas `write_rate` rendah | tidak ada lonjakan QoS/loss |
| **Aktif penuh** | Semua invarian berlaku | stabil ≥ 72 jam |

Setiap tahap punya **gerbang** yang harus disetujui operator; tidak ada lompatan
tahap.

---

## 4. Strategi rollback

| Pemicu | Rollback ke | Cara |
|---|---|---|
| Operator menekan Rollback | peta nominal | `POST /control/rollback` → actuator menulis |
| Galat API berulang | last-known-good | otomatis oleh C9 |
| Verifikasi tulis gagal | last-known-good | otomatis oleh C9 |
| QoS klien memburuk (alarm) | peta sebelumnya | manual oleh operator |
| Kontroler crash | **peta terakhir di router** | tidak ada aksi; data plane tetap |
| Store rusak | peta nominal | operator memutuskan |

**Aturan emas:** rollback **tidak pernah** memutus koneksi aktif; ia hanya
mengubah pemetaan bucket untuk koneksi baru. Karena itu rollback aman dilakukan
kapan saja.

---

## 5. Keamanan

### 5.1 Akun dan hak

| Akun | Digunakan oleh | Hak |
|---|---|---|
| `ctrl-ro` (router) | baca statistik | `read`, `api`, `rest-api` |
| `ctrl-rw` (router) | actuator | `read`, `write`, `api`, `rest-api`, dibatasi alamat sumber |
| `ctrl` (OS) | service | tanpa sudo; hanya folder `/opt/ctrl` |
| operator | dashboard | token baca + aksi pause/rollback |

Kredensial disimpan di `/etc/ctrl/ctrl.env` (izin `600`, pemilik `ctrl`), **tidak**
di repo. `06_KONTRAK_API_DAN_INTERFACE.md` hanya mereferensikan nama variabel.

### 5.2 Jaringan

- REST router hanya menerima koneksi dari `10.99.0.0/24`.
- Dashboard hanya di LAN; bila perlu akses jarak jauh, gunakan VPN (bukan port
  forward).
- Probe VLAN terpisah dari LAN pelanggan.
- Firewall router: tolak `rest-api` dari WAN.

### 5.3 Integritas keputusan

- Setiap tulis menyertakan `config_version` dan `threshold_version`; log tidak
  dapat diubah tanpa jejak (append-only di level aplikasi).
- Perubahan konfigurasi di produksi memerlukan `confirm_token` dan dicatat
  `approved_by`.
- Endpoint API tidak menerima perintah mentah ke router; semua lewat validasi
  C8.

### 5.4 Ancaman dan mitigasi

| Ancaman | Dampak | Mitigasi |
|---|---|---|
| Kredensial bocor | penyerang mengubah rute | hak minimum, sumber IP dibatasi, rotasi berkala |
| Replay request API | perubahan tak sah | token per sesi + audit |
| Kontroler disusupi | keputusan palsu | isolasi VLAN, tanpa akses internet keluar |
| Data store dimanipulasi | analisis salah | backup harian + hash konfigurasi |
| Serangan ke dashboard | pengambilalihan | LAN-only, autentikasi, rate limit |

---

## 6. Runbook singkat

### 6.1 Pemeriksaan harian (5 menit)

1. `GET /status` → semua jalur punya status valid; mode sesuai harapan.
2. Cek `write_count` 24 jam terakhir: wajar (tidak ada badai tulis).
3. Cek `incident` baru dan `coverage` metrik kemarin.
4. Cek disk store < 70%.
5. Cek sertifikat/token belum kedaluwarsa.

### 6.2 Jika jalur flapping (F tinggi)

1. Lihat `decision_log` 1 jam: apakah `remap_count` kecil tapi sering?
2. Periksa `threshold_history`: apakah `h↑/h↓` terlalu rendah?
3. Periksa data probe: apakah target probe sendiri tidak stabil?
4. Tindakan: naikkan `hold_time`, atau naikkan `h_min` sementara; catat sebagai
   insiden agar tidak mengubah data eksperimen tanpa jejak.

### 6.3 Jika kontroler mati

1. Data plane tetap jalan (peta terakhir).
2. Nyalakan ulang `ctrl-fast`; periksa pemulihan `cusum_state`.
3. Jika state hilang → status `TIDAK_DIKETAHUI`; jangan aktifkan `active` sampai
   `k` siklus valid.
4. Catat durasi *downtime* di `incident`.

### 6.4 Jika router di-reboot

1. Router memuat konfigurasi startup (harus memuat peta nominal).
2. Setelah router hidup, C9 membaca peta aktual dan merekonsiliasi dengan
   `bucket_map` terakhir di store.
3. Jika berbeda, tulis peta terakhir (mode aktif) atau catat perbedaan (shadow).

---

## 7. Backup dan pemulihan

| Objek | Frekuensi | Metode | Uji pulih |
|---|---|---|---|
| Store SQLite | harian | `VACUUM INTO` + rotasi 14 hari | bulanan |
| Konfigurasi | setiap perubahan | git (tanpa kredensial) + `config_version` | setiap apply |
| Konfigurasi router | sebelum/sesudah perubahan besar | ekspor `/export` | sebelum go-live |
| Log keputusan | otomatis (append) | ikut store | — |

**Uji pulih wajib:** minimal sekali sebelum go-live, pulihkan store ke mesin
bersih dan jalankan replay; hasil harus identik dengan aslinya.

---

## 8. Kepatuhan dan etika operasi

- Tidak ada injeksi gangguan pada jalur produksi tanpa jendela pemeliharaan.
- Pelanggan tidak boleh mengalami pemutusan koneksi akibat perubahan kebijakan;
  ini dijaga invarian komitmen per-koneksi dan diverifikasi di uji gateway.
- Data pelanggan yang diekspor dibatasi pada metadata koneksi (bukan isi), dan
  hanya untuk analisis penelitian.

---

## Cek pemahaman

1. Mengapa kontroler diletakkan di LAN manajemen, bukan di jalur data?
2. Apa yang terjadi pada data plane bila kontroler crash?
3. Mengapa rollback aman dilakukan kapan saja?
4. Mengapa akun tulis router dibatasi alamat sumbernya?
5. Apa langkah pertama setelah router reboot?
6. Mengapa perubahan ambang saat eksperimen harus dicatat sebagai insiden?
