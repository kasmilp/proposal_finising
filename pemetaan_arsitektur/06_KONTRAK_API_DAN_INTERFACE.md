# 06. Kontrak API dan Interface

> Arsitektur ini hanya kuat jika antarmukanya **eksplisit**. Semua komunikasi
> kontroler ↔ router (via **RouterOS API-SSL**), kontroler ↔ dashboard, dan
> konfigurasi `config/site.yaml` punya kontrak di file ini.

---

## 1. Peta antarmuka

| ID | Dari | Ke | Protokol | Arah | Keterangan |
|---|---|---|---|---|---|
| IF-1 | Kontroler (C2) | Router R1 | **RouterOS API-SSL** (`:8729`, `librouteros`) | ⇄ | pemicu `/ping count=1 interface=<wan>` (`M = 2` target × 3 WAN) |
| IF-2 | Kontroler (C9) | Router R1 | **RouterOS API-SSL** (`:8729`, `librouteros`) | ⇄ | baca `/ip/firewall/mangle/print`, tulis `new-routing-mark` via `/ip/firewall/mangle/set` (fase aktif) |
| IF-3 | Kontroler (C11) | Router R1 | **RouterOS API-SSL** (`:8729`, `librouteros`) | ← | snapshot `/ip/firewall/connection/print`, `/ip/firewall/mangle/print`, `/interface/print` (tiap `120 s`) |
| IF-4 | Operator | Kontroler (C13) | HTTP/JSON (LAN manajemen) | ⇄ | status jalur, grafik CUSUM, pause, rollback |
| IF-5 | Peneliti | Kontroler | CLI + berkas JSONL / ekspor CSV/Parquet | ← | replay offline, kalibrasi `q_0`, uji statistik |
| IF-6 | Kontroler (C12) | Modul pembanding | dalam proses + `nftables`/`tc netem` di K1 | → | evaluasi counterfactual `B/C/E` & uji terkendali |
| IF-7 | Host OS | Kontroler (C14) | berkas `site.yaml` + `/etc/ctrl/ctrl.env` | → | konfigurasi berversi & kredensial |

> **Mengapa bukan RouterOS REST API (`https://<router>:443/rest`)?**
> Verifikasi lapangan pra-penelitian (`proposal_baru.docx` Subbab 2.3.1 &
> Tabel 3) membuktikan bahwa REST API tidak dapat digunakan dari luar jaringan
> manajemen router, sedangkan **RouterOS API-SSL (port 8729)** melalui pustaka
> **`librouteros ≥ 3.2`** telah terbukti stabil pada pengumpulan 19 sesi (~106
> jam efektif) di `Kolektor_Baseline/collector.py`.

---

## 2. IF-1 & IF-3: Kontrak baca & probe (`ctrl-ro`, RouterOS API-SSL)

Koneksi dibuat dengan `librouteros.connect(host=ROS_HOST, port=8729, username=ROS_USER, password=ROS_PASS, timeout=ROS_TIMEOUT, ssl_wrapper=...)` (selaras
`collector.py` baris 139–156 & 371–378).

### 2.1 Eksekusi probe `/ping` per antarmuka WAN (IF-1)

```python
rows = list(api(
    "/ping",
    address=target,        # "1.1.1.1" atau "8.8.8.8"
    count="1",
    interface=interface,   # "ether3-ISP-C" | "ether1-ISP-A" | "ether2-ISP-B"
))
```

| Aspek | Nilai acuan proposal & `collector.py` | Catatan |
|---|---|---|
| Protokol uji | ICMP echo via `/ping` RouterOS | dieksekusi di router, keluar tepat lewat `interface=<wan>` |
| Target per jalur | `M = 2` (`1.1.1.1`, `8.8.8.8`) | dua penyedia publik independen |
| Paket per panggilan | `count = 1` | ringan; 6 panggilan berurutan per siklus |
| Interval siklus efektif | `Δt ≈ 6 s` | ~6 s karena 6 `/ping` berurutan |
| Penanda buruk (`bad`) | `received == 0` atau `rtt_ms > med_W + 30 ms` | jendela median bergulir `W = 900 s` (~150 siklus) |
| Validasi jalur | cabut/nonaktifkan satu jalur uji | pastikan hanya probe antarmuka tersebut yang gagal |

### 2.2 Pembacaan statistik & stok koneksi (IF-3)

Selaras `READ_PATHS` dan `read_connections()` pada `collector.py`:

| Path RouterOS API-SSL | Interval | Kegunaan |
|---|---|---|
| `/ip/firewall/connection/print` | `120 s` | stok koneksi `K` (`total` & `by_mark` per `connection-mark`) |
| `/ip/firewall/mangle/print` | `60 s` / `120 s` | counter `connection-state=new` (laju `λ`) & audit peta PCC aktif |
| `/interface/print` | `10 s` / `120 s` | counter byte RX/TX → beban `B(t)` & *headroom* `H(t)` |
| `/ip/route/print` | `60 s` | verifikasi gateway & tabel rute per `routing-mark` |
| `/system/resource/print` | `10 s` | pantau CPU/RAM RB1100AHx4 agar polling tetap ringan |
| `/system/identity/print` | saat `--check` / `3600 s` | verifikasi identitas router target |

---

## 3. IF-2: Kontrak tulis PCC (`ctrl-rw`, adapter `routeros_apissl`)

Hanya aktif pada **fase aktif** (`shadow: false`). Memakai akun terpisah
`ctrl-rw` yang hak tulisnya dibatasi pada aturan mangle PCC.

### 3.1 Membaca peta PCC saat ini

```python
rows = list(api("/ip/firewall/mangle/print"))
# Filter aturan dengan comment berpola "PCC bucket NN" atau matcher
# per-connection-classifier = "both-addresses-and-ports:N/j"
```

Contoh objek respons RouterOS (dipotong):

```json
{
  ".id": "*1A",
  "chain": "prerouting",
  "action": "mark-routing",
  "per-connection-classifier": "both-addresses-and-ports:3/1",
  "new-routing-mark": "to-SL-A",
  "passthrough": "no",
  "comment": "PCC bucket 01"
}
```

### 3.2 Menulis perubahan pemetaan (hanya kelompok dalam `bucket_delta`)

Selaras Subbab 2.5.5 (`proposal_baru.docx`), pemindahan kelompok hash dilakukan
dengan **mengubah `new-routing-mark`** pada aturan mangle untuk kelompok yang
berpindah:

```python
# Contoh: saat SL-A dievakuasi pada N=3, kelompok 3/1 (.id="*1A") pindah ke FO
api("/ip/firewall/mangle/set", **{
    ".id": "*1A",
    "new-routing-mark": "to-FO",
})
```

| Aspek | Aturan kontrak |
|---|---|
| Idempoten | memanggil `/set` dengan `new-routing-mark` yang sama menghasilkan state identik |
| Tulis minimal | jumlah panggilan `/set` = `remap_count` (0 bila peta tidak berubah) |
| Verifikasi baca-balik | setelah seluruh diff ditulis, panggil `/ip/firewall/mangle/print` dan pastikan seluruh kelompok cocok dengan `bucket_map_baru` |
| Timeout & retry | timeout `3 s` per panggilan; retry ≤ `3×` dengan backoff `100 / 300 / 900 ms` |
| Komitmen per-koneksi | koneksi lama yang sudah tertambat oleh NAT/conntrack tidak disentuh |

### 3.3 Model galat RouterOS API-SSL (`librouteros`)

| Kondisi | Deteksi | Tindakan adapter |
|---|---|---|
| Kredensial / izin salah | `TrapError` (`cannot log in` / `not enough permissions`) | hentikan tulis, alarm `AUTH_FAIL` / `PERM_FAIL`, jangan retry |
| `.id` aturan mangle berubah/hilang | `TrapError` (`no such item`) | baca ulang `/ip/firewall/mangle/print`, rekonsiliasi berdasarkan `comment` |
| Timeout / koneksi TCP/TLS putus | `ConnectionError` / `socket.timeout` | tutup socket, retry backoff ≤ 3×; jika tetap gagal, pertahankan *last-known-good* & alarm `DEGRADED` |
| Baca-balik tidak cocok | `actual_map != target_map` | tulis balik peta *last-known-good* + alarm `VERIFY_MISMATCH` |

---

## 4. IF-4: API kontroler untuk operator (LAN manajemen)

Basis: `http://<kontroler-mgmt>:8080/api/v1`, autentikasi token (LAN manajemen
saja).

### 4.1 `GET /status`

```json
{
  "api_version": 1,
  "mode": "shadow",
  "scenario": "D",
  "frozen": false,
  "siklus_k": 18420,
  "links": [
    {"link_id": "FO",   "interface": "ether3-ISP-C", "status": "SEHAT",      "S_down": 0.00, "S_up": 0.00, "h_down": 12.0, "h_up": 48.0},
    {"link_id": "SL-A", "interface": "ether1-ISP-A", "status": "DIEVAKUASI", "S_down": 0.00, "S_up": 8.64, "h_down": 12.0, "h_up": 48.0},
    {"link_id": "SL-B", "interface": "ether2-ISP-B", "status": "SEHAT",      "S_down": 0.00, "S_up": 0.00, "h_down": 12.0, "h_up": 48.0}
  ],
  "bucket_map": ["FO", "FO", "SL-B"],
  "threshold_version": 41,
  "config_version": 7,
  "last_write": {"siklus_k": 18405, "remap_count": 1, "verify_ok": true}
}
```

### 4.2 `GET /history?from=...&to=...`

Mengembalikan ringkasan deret waktu `cusum_sample`, `decision_log`, dan
`threshold_update` dari indeks analitik / JSONL untuk grafik dashboard.

### 4.3 `POST /control/pause` dan `POST /control/resume`

Mengubah flag `frozen` pada `runtime_state.json`. Saat `frozen = true`, C9 tidak
menulis ke router, sedangkan C2–C5 dan C10 tetap merekam data agar deret waktu
tidak bolong.

### 4.4 `POST /control/rollback`

```json
{ "target": "nominal", "reason": "operator: kembalikan ke rasio 1:1:1" }
```

Efek: target peta diisi peta nominal (`["FO", "SL-A", "SL-B"]` untuk `N = 3`),
dieksekusi melewati C8 → C9, dan dicatat di JSONL sebagai `trigger = ROLLBACK`.

### 4.5 `POST /config/apply`

Memvalidasi konfigurasi baru lewat C14 dan menyimpannya sebagai record
`config_version` baru. **Ditolak pada `mode = active`** tanpa `confirm_token`
dan `approved_by`.

### 4.6 `GET /export?format=jsonl|csv&from=...&to=...`

Unduhan data penelitian beserta metadata `config_version` dan hash SHA-256.

---

## 5. IF-7: Format konfigurasi (`config/site.yaml`)

```yaml
version: 7
site:
  name: "RT/RW Net Desa Waeura, Kab. Buru, Maluku"
  site_label: "waeura-buru"
  router_label: "rb1100-prod"
  timezone: "Asia/Jayapura"             # WIT (UTC+9, Provinsi Maluku)

clock:
  dt_seconds: 6.0                       # interval siklus efektif kolektor (6x /ping)
  slow_loop_seconds: 120                # loop lambat tiap 2 menit (connection_stock)
  hold_time_seconds: 0.0                # 0 pada replay murni; opsional saat aktif

probe:
  method: "routeros_ping"               # via API-SSL /ping count=1 interface=<wan>
  targets_per_link: 2
  targets:
    - "1.1.1.1"
    - "8.8.8.8"
  timeout_seconds: 10.0
  bad_rtt_margin_ms: 30
  median_window_seconds: 900            # ~150 siklus pada dt = 6 s

links:
  - id: "FO"
    wan_slot: "WAN1"
    interface: "ether3-ISP-C"
    routing_mark: "to-FO"
    media: "fiber"
    isp: "indihome"
    srlg: "G_FO"
    capacity_mbps: 82                   # kapasitas efektif teramati studi pendahuluan
    nominal_weight: 0.3333333
  - id: "SL-A"
    wan_slot: "WAN2"
    interface: "ether1-ISP-A"
    routing_mark: "to-SL-A"
    media: "leo"
    isp: "starlink_a"
    srlg: "G_LEO"
    capacity_mbps: 80                   # contoh kapasitas efektif; sesuaikan pengukuran
    nominal_weight: 0.3333333
  - id: "SL-B"
    wan_slot: "WAN3"
    interface: "ether2-ISP-B"
    routing_mark: "to-SL-B"
    media: "leo"
    isp: "starlink_b"
    srlg: "G_LEO"
    capacity_mbps: 80                   # contoh kapasitas efektif; sesuaikan pengukuran
    nominal_weight: 0.3333334

llr:
  mode: "two_value"                     # two_value (utama) | bernoulli_bit (pembanding)
  p1: 0.25
  # Kalibrasi awal 19 sesi (~106 jam, Tabel 5 & 6 proposal)
  per_link:
    FO:   { "11": 8.48, "other": -0.288, "D_down": 1.90, "D_up": 0.29 }
    SL-A: { "11": 3.63, "other": -0.288, "D_down": 0.71, "D_up": 0.26 }
    SL-B: { "11": 3.74, "other": -0.288, "D_down": 0.74, "D_up": 0.26 }

thresholds:
  mode: "adaptive_operational"          # Pers. (6)–(9) Subbab 2.5.4
  h_min: 0.5
  h_max: 60.0                           # mencakup h_up = 48 (Tabel 11 & Gambar 4)
  beta_0: 1.0                           # dikunci dari kalibrasi Simulation Prototyping
  eps_H: 0.05                           # konstanta pengaman saat H -> 0
  nu_min: 0.00001                       # lantai laju kejadian bila jendela kosong

quantizer:
  buckets: 3                            # 3 (eksisting 1:1:1) atau 12 (granularitas halus)
  remap_max_per_cycle: 2                # <= buckets
  method: "minimal_remap"               # Pers. (10), Hamilton largest-remainder

safety:
  write_rate_limit_per_min: 6
  api_retry: { "count": 3, "backoff_ms": [100, 300, 900] }
  verify_after_write: true
  fail_safe: "last_known_good"

actuator:
  adapter: "routeros_apissl"            # routeros_apissl | nftables | null
  host_env: "ROS_HOST"
  port: 8729
  tls: true
  ro_user_env: "ROS_RO_USER"
  ro_pass_env: "ROS_RO_PASS"
  rw_user_env: "ROS_RW_USER"
  rw_pass_env: "ROS_RW_PASS"
  comment_prefix: "PCC bucket"

store:
  primary: "jsonl"
  out_dir: "data"
  lock_file: "logs/collector.lock"
  checkpoint_file: "state/runtime_state.json"
  analytics_index:
    enabled: true
    engine: "sqlite"
    path: "data/analytics_index.sqlite3"
    wal: true
  retention_days:
    jsonl_raw: 30
    jsonl_gz: 365

scenario:
  name: "D"                             # A | B | C | D | E
  shadow: true
```

**Aturan validasi wajib (C14):**

1. `Σ nominal_weight == 1.0` (`±1e-6`).
2. Setiap jalur unik dan wajib memiliki `id`, `interface`, `routing_mark`,
   `srlg`, dan `capacity_mbps > 0`.
3. `buckets ≥ 3` dan `remap_max_per_cycle ≤ buckets`.
4. Tabel `llr` tersedia untuk setiap `link_id` dengan `D_down > 0`, `D_up > 0`.
5. `0 < h_min < h_max`, `beta_0 > 0`, `eps_H > 0`, `nu_min > 0`.
6. Tidak ada kredensial literal di `site.yaml`; hanya referensi nama variabel
   environment (`*_env`).
7. Jika `shadow: false`, `scenario.name` wajib `"D"` (hanya kebijakan usulan
   yang diizinkan mengubah router produksi).

---

## 6. IF-6: Kontrak pembanding mode bayangan & uji terkendali

| Aksi | Mekanisme | Tujuan |
|---|---|---|
| Evaluasi kebijakan `B`, `C`, `E` (counterfactual) | modul kebijakan dalam proses kontroler | perbandingan berpasangan pada stream probe identik |
| Realisasi aktuator pembanding | Linux `nftables` (`jhash` / `numgen`) di host K1 | membuktikan independensi terhadap merek perangkat |
| Injeksi gangguan terkendali | `tc netem` + antrean pembatas (*tbf*) di K1 / segmen uji | menguji transien 15 s, *rain fade*, SRLG, dan *headroom* sempit |
| Pengukuran QoS sisi klien | `ping`, `iperf3`, `speedtest-cli` di PC1 (segmen SW2) | verifikasi `H2` |

---

## 7. Versi dan kompatibilitas

- Seluruh respons HTTP IF-4 menyertakan `api_version` (dimulai dari `1`).
- `config_version` dan `threshold_version` adalah identitas reproduksi data di
  JSONL, bukan versi API.

---

## Cek pemahaman

1. Mengapa kontrak router pada file ini memakai RouterOS API-SSL (`port 8729`,
   `librouteros`), bukan HTTPS REST API?
2. Field apa yang diubah pada `/ip/firewall/mangle/set` saat kelompok PCC
   dipindahkan dari `SL-A` ke `FO`?
3. Mengapa `h_max` pada konfigurasi harus lebih besar dari `48` (misalnya
   `60.0`)?
4. Mengapa zona waktu konfigurasi ditetapkan `Asia/Jayapura` (WIT)?
5. Apa fungsi parameter `eps_H` dan `nu_min` pada `config/site.yaml`?
