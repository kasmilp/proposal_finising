# 06. Kontrak API dan Interface

> Arsitektur ini hanya kuat jika antarmukanya **eksplisit**. Semua komunikasi
> kontroler ↔ router, kontroler ↔ dashboard, dan konfigurasi punya kontrak di
> file ini.

---

## 1. Peta antarmuka

| ID | Dari | Ke | Protokol | Arah | Keterangan |
|---|---|---|---|---|---|
| IF-1 | Kontroler (C2) | Router | ICMP/UDP | ⇄ | probe per jalur |
| IF-2 | Kontroler (C9) | Router | HTTPS REST | ⇄ | baca statistik, tulis mangle/route |
| IF-3 | Kontroler (C11) | Router | HTTPS REST | ← | snapshot tabel koneksi |
| IF-4 | Operator | Kontroler (C13) | HTTP/JSON | ⇄ | status, pause, rollback |
| IF-5 | Peneliti | Kontroler | CLI/HTTP | ← | ekspor, replay |
| IF-6 | Kontroler (C12) | Log pembanding | file/SQLite | → | hasil replay & mode bayangan (counterfactual) |
| IF-7 | Host | Kontroler | file/env | → | konfigurasi & kredensial |

---

## 2. IF-2: RouterOS REST (adapter `routeros_rest`)

**Basis:** `https://<router>:443/rest`, autentikasi HTTP Basic (user khusus,
hak minimum). TLS dengan sertifikat self-signed dapat dipakai di LAN mgmt, tetapi
verifikasi sertifikat sebaiknya diaktifkan.

### 2.1 Baca konfigurasi PCC

```
GET /rest/ip/firewall/mangle?comment~"PCC"
```

Respons (dipotong):

```json
[
  {
    ".id": "*1A",
    "chain": "prerouting",
    "action": "mark-connection",
    "new-connection-mark": "conn-b05",
    "passthrough": "yes",
    "comment": "PCC bucket 05"
  }
]
```

Kontrak yang dipakai adapter:

- Setiap aturan PCC mengenali dirinya lewat `comment` berpola `PCC bucket NN`.
- `bucket_map` direkonstruksi dari `new-connection-mark` per bucket.

### 2.2 Tulis pemetaan (hanya bucket yang berubah)

```
PATCH /rest/ip/firewall/mangle/<id>
{ "new-connection-mark": "conn-b05", "comment": "PCC bucket 05" }
```

Untuk perubahan massal, adapter mengirim **batch** dan menghitung ulang
`connection-mark` + `routing-mark` terkait. Kontrak:

| Aspek | Aturan |
|---|---|
| Idempoten | mengirim ulang PATCH yang sama tidak mengubah hasil |
| Atomik per bucket | satu bucket tidak boleh setengah dipindah |
| Jumlah request | ≤ `remap_count × 2` (mangle + route) |
| Verifikasi | setelah PATCH, `GET` ulang dan bandingkan |
| Timeout | 3 s per request; retry ≤ 3 dengan backoff 100/300/900 ms |

### 2.3 Tulis rute (bila perlu)

```
PATCH /rest/ip/route/<id>
{ "gateway": "<gateway-jalur>" }
```

### 2.4 Baca statistik & tabel koneksi

```
GET /rest/ip/firewall/connection
GET /rest/interface
GET /rest/ip/route
GET /rest/system/resource
```

`connection` dipakai untuk `λ` dan `L`; `interface` untuk utilisasi dan `H`.

### 2.5 Model galat RouterOS

| Kondisi | Deteksi | Tindakan adapter |
|---|---|---|
| Kredensial salah | HTTP 401 | hentikan, alarm `AUTH_FAIL`, jangan retry |
| Objek hilang | HTTP 404 | baca ulang seluruh peta, rekonsiliasi |
| Validasi gagal | HTTP 400 | jangan retry; rollback + alarm |
| Konflik | HTTP 409 | retry sekali setelah baca ulang |
| Server error | HTTP 5xx | retry backoff; setelah 3× rollback |
| Timeout / koneksi putus | exception | retry backoff; setelah 3× rollback |

---

## 3. IF-1: Kontrak probe

| Aspek | Nilai (contoh) | Catatan |
|---|---|---|
| Protokol | ICMP echo (fallback UDP) | ICMP bisa diblokir target |
| Target per jalur | `M = 2` | target stabil, mis. 1.1.1.1 dan 8.8.8.8 |
| Timeout | 1000 ms | satu target boleh gagal |
| Interval | `Δt ≈ 2,3 s` | jitter antar siklus diacak kecil |
| Source | IP per-WAN | wajib agar probe mewakili jalur |
| Ukuran payload | 32–64 byte | hindari fragmentasi |
| Marking | probe ditandai agar tidak dihitung sebagai trafik pelanggan | lihat catatan |

**Catatan penting.** Probe harus **keluar lewat jalur yang diukur**. Jika
kontroler mengirim probe dengan `SO_BINDTODEVICE` ke antarmuka probe VLAN, router
harus merutekan VLAN itu ke jalur yang benar (policy routing per source). Uji
validasi: matikan satu jalur, pastikan hanya probe jalur itu yang gagal.

---

## 4. IF-4: API kontroler untuk operator

Basis: `http://<kontroler>:8080/api/v1`, autentikasi token (LAN saja).

### 4.1 `GET /status`

```json
{
  "mode": "active",
  "frozen": false,
  "cycle_k": 184203,
  "links": [
    {"link_id": "WAN1", "status": "SEHAT",       "s_down": 0.12, "s_up": 0.0, "h_down": 3.10, "h_up": 9.90},
    {"link_id": "WAN2", "status": "DIEVAKUASI",  "s_down": 0.00, "s_up": 1.44, "h_down": 3.10, "h_up": 9.90},
    {"link_id": "WAN3", "status": "SEHAT",       "s_down": 0.00, "s_up": 0.0, "h_down": 3.10, "h_up": 9.90}
  ],
  "bucket_map": ["WAN1","WAN1","WAN1","WAN1","WAN1","WAN1","WAN1","WAN1",
                 "WAN3","WAN3","WAN3","WAN3"],
  "threshold_version": 41,
  "config_version": 7,
  "last_write": {"cycle_k": 184190, "remap_count": 3, "verify_ok": true}
}
```

### 4.2 `GET /history?from=...&to=...`

Mengembalikan `probe_sample` teragregasi per menit, `decision_log`, dan
`bucket_map_history` untuk grafik riwayat.

### 4.3 `POST /control/pause`, `POST /control/resume`

Mengubah `runtime_state.frozen`. Saat `frozen`, actuator tidak menulis. Status
jalur **tetap dihitung** agar data tidak hilang.

### 4.4 `POST /control/rollback`

```json
{ "target": "nominal", "reason": "operator: koneksi tidak stabil" }
```

Efek: peta bucket diisi nominal, ditulis oleh actuator (bukan langsung ke
router), dicatat sebagai `reason = ROLLBACK`.

### 4.5 `POST /config/apply`

Menerima konfigurasi baru; divalidasi oleh C14 dan disimpan sebagai
`config_version` baru dengan `approved_by`. **Ditolak saat `mode=active`** kecuali
ada field `confirm_token` dari operator.

### 4.6 `GET /export?format=csv&table=probe_sample&from=...&to=...`

Unduhan untuk peneliti; menyertakan `config_version` dan `hash`.

---

## 5. IF-7: Format konfigurasi

File `config/site.yaml` (contoh; ganti `<...>`):

```yaml
version: 7
site:
  name: "RT/RW Net <lokasi>"
  timezone: "Asia/Makassar"

clock:
  dt_seconds: 2.3
  slow_loop_seconds: 60
  hold_time_seconds: 4.6

probe:
  targets_per_link: 2
  targets:
    - "1.1.1.1"
    - "8.8.8.8"
  timeout_ms: 1000
  bad_rtt_margin_ms: 30
  median_window: 30

links:
  - id: WAN1
    media: fiber
    isp: indihome
    srlg: G_FO
    capacity_mbps: 100
    nominal_weight: 0.40
    probe_source: "10.97.0.11"
    gateway: "<gateway-fo>"
  - id: WAN2
    media: leo
    isp: starlink_a
    srlg: G_LEO
    capacity_mbps: 80
    nominal_weight: 0.30
    probe_source: "10.97.0.12"
    gateway: "192.168.100.1"
  - id: WAN3
    media: leo
    isp: starlink_b
    srlg: G_LEO
    capacity_mbps: 80
    nominal_weight: 0.30
    probe_source: "10.97.0.13"
    gateway: "192.168.101.1"

llr:
  leo:  { "11":  4.40, "other": -0.288 }
  fo:   { "11":  5.34, "other": -0.288 }

thresholds:
  mode: cost_aware
  h_min: 0.5
  h_max: 20.0
  asymmetry_cap: 8.0
  beta_headroom: { "near": 0.2, "far": 1.0 }

quantizer:
  buckets: 12
  remap_max_per_cycle: 4
  method: "minimal_remap"

safety:
  write_rate_limit_per_min: 6
  api_retry: { "count": 3, "backoff_ms": [100, 300, 900] }
  verify_after_write: true
  fail_safe: "last_known_good"

actuator:
  adapter: routeros_rest
  base_url: "https://10.99.0.2/rest"
  username_env: "ROS_USER"
  password_env: "ROS_PASS"
  comment_prefix: "PCC bucket"

store:
  path: "data/controller.sqlite3"
  wal: true
  retention_days:
    probe_sample: 14
    bucket_map_history: 30
    connection_stats: 90

scenario:
  name: D            # A | B | C | D | E
  shadow: true
```

**Aturan validasi (dijalankan C14):**

1. `Σ nominal_weight == 1.0` (±1e-6).
2. Setiap `link_id` unik dan punya `srlg`, `capacity_mbps`, `probe_source`.
3. `buckets ≥ 2` dan `Σ round(nominal_weight × buckets) == buckets`.
4. Tabel `llr` mencakup `2^targets_per_link` pola (atau `11` + `other` untuk M=2).
5. `h_min < h_max`, `asymmetry_cap ≥ 1`.
6. `remap_max_per_cycle ≤ buckets`.
7. Tidak ada kredensial literal; hanya referensi variabel environment.
8. Jika `shadow: false` dan `scenario != D`, tolak (hanya D yang diusulkan untuk aktif).

---

## 6. IF-6: Kontrak pembanding mode bayangan

| Aksi | Mekanisme | Tujuan |
|---|---|---|
| Terapkan kebijakan B/C/E (counterfactual) | modul kebijakan dalam proses kontroler | pembanding serentak dari stream probe yang sama |
| Injeksi `tc netem` | SSH `tc qdisc` di K1 (jalur probe) | gangguan terkendali |
| Ambil hasil QoS | HTTP/CLI klien uji | ping, iperf3, speedtest |
| Reset | skrip | awal sesi bersih |

Perhitungan pembanding berjalan di dalam proses kontroler, sehingga ia **tidak
memegang kredensial tulis** router produksi R1 maupun antarmuka jaringan
tambahan apa pun.

---

## 7. Versi dan kompatibilitas

- Semua payload API menyertakan `api_version` (mulai `1`).
- Perubahan yang memutus kompatibilitas menaikkan `api_version` dan
  mendokumentasikan migrasi di `09_KEPUTUSAN_ARSITEKTUR_ADR.md`.
- `config_version` dan `threshold_version` **bukan** versi API; keduanya
  identitas data untuk reproduksi.

---

## Cek pemahaman

1. Mengapa adapter menulis "batch per bucket" dan bukan menulis ulang seluruh peta?
2. Mengapa probe harus memakai source per-WAN?
3. Endpoint mana yang boleh mengubah peta bucket, dan mengapa bukan endpoint lain?
4. Mengapa `config/apply` ditolak saat mode `active` tanpa konfirmasi?
5. Apa yang terjadi bila baca-balik setelah PATCH tidak cocok?
