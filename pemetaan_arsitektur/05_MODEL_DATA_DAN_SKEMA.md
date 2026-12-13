# 05. Model Data dan Skema

> Statistik CUSUM bergantung pada **urutan** pengamatan, bukan hanya nilai
> sesaat, dan setiap perubahan pemetaan PCC harus dapat diaudit. Mengikuti
> Tabel 3, Subbab 2.5.2, Tabel 4 `proposal_baru.docx`, serta implementasi
> `Kolektor_Baseline/collector.py`, penyimpanan primer sistem adalah **berkas
> JSONL append-only** bertanda jenis (*tagged record*), disertai checkpoint state
> ringan dan indeks analitik SQLite/Parquet opsional untuk kueri statistik.

---

## 1. Prinsip penyimpanan

| Prinsip | Konsekuensi desain |
|---|---|
| Format konsisten dengan kolektor baseline | Setiap baris JSONL memakai amplop `{ts_utc, site, router, kind, data}` (`collector.py` baris 345–356) |
| Urutan terjaga | Setiap siklus memiliki `siklus_k` monotonik + `t_mono`; satu proses aktif per direktori (`logs/collector.lock`) |
| Sesi terisolasi | Setiap proses membuka berkas baru `<tag>_<router>_<YYYYMMDD_HHMMSS>_p<pid>.jsonl` (mode eksklusif `x`) |
| Reproduksibilitas penuh | Record keputusan & CUSUM mencatat `config_version` dan `threshold_version` |
| Audit tanpa celah | Jumlah record `decision_log` dengan `write = true` sama persis dengan jumlah panggilan tulis sukses API-SSL |
| Pemisahan tulis dan analitik | Loop cepat hanya melakukan *append* JSONL (latensi sangat rendah); indeks analitik SQLite/pandas dibangun secara terpisah untuk kueri SQL/dashboard |

---

## 2. Penyimpanan primer: Skema record JSONL

Setiap baris pada berkas JSONL adalah satu objek JSON:

```json
{
  "ts_utc": "2026-12-08T04:15:06.124100+00:00",
  "site": "waeura-buru",
  "router": "rb1100-prod",
  "kind": "<jenis_record>",
  "data": { ... }
}
```

### 2.1 Record warisan kolektor baseline (`Kolektor_Baseline/collector.py`)

| `kind` | Interval | Field utama pada `data` | Peran dalam sistem |
|---|---|---|---|
| `meta` | awal sesi | `version`, `host`, `port` (`8729`), `probe_targets`, `probe_interfaces`, `intervals`, `read_only`, `pid` | identitas sesi & konfigurasi koneksi |
| `probe` | `Δt ≈ 6 s` (6×/siklus) | `siklus_k`, `link_id` (`FO`/`SL-A`/`SL-B`), `interface`, `target`, `success`, `rtt_ms`, `packet_loss`, `sent`, `received`, `bad` | observasi `/ping` per target & antarmuka WAN |
| `connection_stock` | `120 s` | `total`, `by_mark` (kamus jumlah koneksi per `connection-mark`) | stok koneksi `K` untuk Hukum Little `L = K / λ` |
| `mangle` | `60 s` / `120 s` | daftar aturan `/ip/firewall/mangle/print` (`.id`, `per-connection-classifier`, `new-routing-mark`, `packets`, `bytes`, `connection-state`) | laju koneksi baru `λ` & audit peta PCC aktual |
| `interface` | `10 s` / `120 s` | daftar `/interface/print` (`name`, `rx-byte`, `tx-byte`, `running`) | perhitungan beban `B(t)` dan *headroom* `H(t)` |
| `resource`, `route` | `10 s` / `60 s` | beban CPU/RAM router, tabel rute aktif | pemantauan kesehatan router & verifikasi gateway |
| `error` | saat galat | `stage` / `path` / `interface`, `error`, `suppressed_errors` | audit gangguan API-SSL tanpa banjir log |

### 2.2 Record tambahan lapisan keputusan (kontroler)

| `kind` | Pemicu | Field utama pada `data` |
|---|---|---|
| `cusum_sample` | tiap siklus × 3 jalur | `siklus_k`, `t_mono`, `link_id`, `pola_y`, `llr`, `llr_mode`, `S_down`, `S_up`, `h_down`, `h_up`, `status`, `threshold_version`, `config_version`, `late` |
| `threshold_update` | loop lambat (`120 s`) | `threshold_version`, `config_version`, `lambda_lps`, `K_total`, `L_mean_s`, `G_s`, `H_headroom`, `beta_h`, `nu_down`, `nu_up`, `per_link: {FO/SL-A/SL-B: {h_down, h_up}}`, `stale` |
| `decision_log` | saat transisi / rollback | `siklus_k`, `t_mono`, `mode` (`shadow`/`active`), `scenario` (`A`–`E`), `write` (bool), `statuses`, `weight_target`, `bucket_map`, `remap_count`, `bucket_delta`, `trigger` (`STATUS_TRANSITION`/`SLOW_LOOP_WEIGHT`/`ROLLBACK`/`MANUAL`), `latency_ms`, `verify_ok`, `rollback`, `config_version`, `threshold_version` |
| `incident` | saat kondisi anomali/lapangan | `link_id`, `kind` (`DEGRADASI`/`PEMULIHAN`/`HUJAN`/`OUTAGE`/`BLIND`/`DEGRADED`/`FROZEN`), `t_start`, `t_end`, `source`, `notes` |
| `config_version` | saat start / apply config | `version`, `sha256`, `payload` (tanpa kredensial), `approved_by` |

### 2.3 Checkpoint state runtime (untuk pemulihan restart cepat)

Disimpan pada `state/runtime_state.json` (tulis atomik via temp-file + rename):
menyimpan `siklus_k` terakhir, `(S_down, S_up, status, last_transition_k)` per
jalur (`FO`, `SL-A`, `SL-B`), `bucket_map` terakhir, `threshold_version`,
`config_version`, dan flag `frozen`.

---

## 3. Pemetaan langsung ke Tabel 4 `proposal_baru.docx`

| # | Kolom Tabel 4 Proposal | Tipe | Lokasi pada record JSONL |
|---|---|---|---|
| 1 | `timestamp`, `siklus_k` | `DATETIME`, `INT` | `ts_utc`, `data.siklus_k` (pada `probe` & `cusum_sample`) |
| 2 | `link_id` | `VARCHAR` | `data.link_id` (`FO` / `SL-A` / `SL-B`, terikat grup SRLG di config) |
| 3 | `rtt_ms`, `success`, `bad` | `FLOAT`, `BOOL` | `probe.data.{rtt_ms, success, bad}` (`bad = 1` bila `!success` atau `rtt_ms > med_W + 30 ms`) |
| 4 | `pola_y`, `llr` | `CHAR(2)`, `FLOAT` | `cusum_sample.data.{pola_y, llr}` |
| 5 | `S_down`, `S_up`, `h_down`, `h_up` | `FLOAT` | `cusum_sample.data.{S_down, S_up, h_down, h_up}` |
| 6 | `status` | `ENUM` | `cusum_sample.data.status` (`SEHAT` / `DIEVAKUASI` / `TIDAK_DIKETAHUI`) |
| 7 | `bucket_map` | `VARCHAR` | `decision_log.data.bucket_map` (mis. `"FO,FO,SL-B"` untuk `N = 3`) |
| 8 | `total`, `by_mark`, `laju_baru` | `INT`, `JSON`, `FLOAT` | `connection_stock.data.{total, by_mark}` (tiap 120 s) + `threshold_update.data.lambda_lps` (dari counter mangle `connection-state=new`) |

---

## 4. Indeks analitik opsional (SQLite WAL / Parquet)

Untuk memudahkan kueri SQL pada dashboard (C13) dan analisis statistik Bab II
(C12), berkas JSONL dapat diindeks secara inkremental ke SQLite WAL (atau dimuat
langsung ke `pandas` / Parquet). Skema ringkas indeks analitik:

```sql
-- Indeks hasil siklus CUSUM (diturunkan dari JSONL cusum_sample)
CREATE TABLE cusum_sample (
    siklus_k          INTEGER NOT NULL,
    link_id           TEXT    NOT NULL,      -- FO | SL-A | SL-B
    t_mono            REAL    NOT NULL,
    ts_utc            TEXT    NOT NULL,
    pola_y            TEXT    NOT NULL,      -- '00','10','01','11'
    llr               REAL    NOT NULL,
    s_down            REAL    NOT NULL,
    s_up              REAL    NOT NULL,
    h_down            REAL    NOT NULL,
    h_up              REAL    NOT NULL,
    status            TEXT    NOT NULL,      -- SEHAT | DIEVAKUASI | TIDAK_DIKETAHUI
    threshold_version INTEGER NOT NULL,
    config_version    INTEGER NOT NULL,
    late              INTEGER NOT NULL DEFAULT 0,
    PRIMARY KEY (siklus_k, link_id)
);

-- Indeks loop lambat (diturunkan dari JSONL connection_stock + threshold_update)
CREATE TABLE slow_loop_stats (
    ts_utc            TEXT    PRIMARY KEY,
    threshold_version INTEGER NOT NULL,
    k_total           INTEGER,               -- total stok koneksi
    by_mark_json      TEXT,                  -- stok per connection-mark
    lambda_lps        REAL,                  -- laju koneksi baru (mangle new)
    l_mean_s          REAL,                  -- Hukum Little: K / lambda
    g_s               REAL,                  -- durasi degradasi historis
    headroom          REAL,                  -- H(t) jalur SEHAT
    beta_h            REAL,                  -- beta_0 / (H + eps_H)
    stale             INTEGER NOT NULL DEFAULT 0
);

-- Indeks keputusan (diturunkan dari JSONL decision_log)
CREATE TABLE decision_log (
    id                INTEGER PRIMARY KEY AUTOINCREMENT,
    siklus_k          INTEGER NOT NULL,
    ts_utc            TEXT    NOT NULL,
    mode              TEXT    NOT NULL,      -- shadow | active
    scenario          TEXT    NOT NULL,      -- A | B | C | D | E
    write_flag        INTEGER NOT NULL,      -- 0/1
    trigger_kind      TEXT    NOT NULL,      -- STATUS_TRANSITION | SLOW_LOOP_WEIGHT | ROLLBACK | MANUAL
    statuses_json     TEXT    NOT NULL,
    bucket_map        TEXT    NOT NULL,
    remap_count       INTEGER NOT NULL,
    latency_ms        REAL,
    verify_ok         INTEGER,
    config_version    INTEGER NOT NULL,
    threshold_version INTEGER NOT NULL
);
CREATE INDEX idx_decision_siklus ON decision_log(siklus_k);

-- Agregat metrik per jam per skenario (diisi C12 Audit)
CREATE TABLE metrics_hourly (
    hour_utc          TEXT    NOT NULL,
    scenario          TEXT    NOT NULL,      -- A | B | C | D | E
    e_exposure        REAL,                  -- porsi beban pada jalur terdegradasi (GT 60 s)
    u_withheld        REAL,                  -- porsi kapasitas jalur SEHAT (GT) yang dievakuasi
    f_status_per_h    REAL,                  -- transisi status per jam
    f_slowloop_per_h  REAL,                  -- remap dari loop lambat per jam (fase aktif)
    evac_delay_s      REAL,
    recover_delay_s   REAL,
    false_alarms      INTEGER,
    qos_delay_ms      REAL,
    qos_jitter_ms     REAL,
    qos_loss_pct      REAL,
    qos_throughput    REAL,
    weather_stratum   TEXT,                  -- cerah | hujan
    load_stratum      TEXT,                  -- normal | sibuk
    headroom_stratum  TEXT,                  -- longgar | langka
    coverage          REAL,                  -- fraksi jam dengan data valid
    PRIMARY KEY (hour_utc, scenario)
);
```

---

## 5. Retensi dan perkiraan volume data (terhitung pada `Δt = 6 s`)

Dengan `Δt = 6 s`, dalam 1 hari (`86.400 s`) terdapat **`14.400` siklus**:

| Jenis record JSONL | Jumlah record / hari | Perkiraan ukuran / hari | Strategi retensi |
|---|---|---|---|
| `probe` (`3 WAN × M = 2`) | `14.400 × 6 = 86.400` | ~15–20 MB (mentah); ~1,5–2 MB (`.jsonl.gz`) | simpan mentah 30 hari, arsip terkompresi `.gz` selamanya |
| `cusum_sample` (`3 WAN`) | `14.400 × 3 = 43.200` | ~8–10 MB (mentah); ~1 MB (`.gz`) | sama dengan `probe` |
| `interface` (tiap `10 s` / `120 s`) | `8.640` / `720` | ~2–5 MB | rotasi harian bersama sesi JSONL |
| `connection_stock` (tiap `120 s`) | `720` | < 0,3 MB | simpan penuh sepanjang penelitian |
| `threshold_update` (tiap `120 s`) | `720` | < 0,3 MB | simpan penuh |
| `decision_log` (berbasis kejadian) | ~10–200 | < 0,1 MB | simpan penuh (audit permanen) |
| **Total estimasi harian** | **~135.000–145.000 baris** | **~25–35 MB mentah (~3–5 MB terkompresi)** | penyimpanan 32 GB mencukupi > 1 tahun data penelitian |

---

## 6. Perhitungan metrik `E`, `U`, dan `F` dari data

### 6.1 Pelabelan *ground truth* degradasi (Subbab 2.6.4)

Untuk setiap jalur `i` dan siklus `k`, tetapkan label keburukan empiris
`GT_deg(i, k) ∈ {0, 1}` berdasarkan **keburukan probe pada seluruh target
(`y = 11`) dalam jendela 60 detik berikutnya** (`[t_k, t_k + 60 s]`), disandingkan
dengan catatan cuaca serta insiden lapangan.

### 6.2 Rumus operasional `E`, `U`, dan `F`

- **Paparan `E`** (porsi koneksi baru atau bobot siklus pada jalur yang
  **teridentifikasi terdegradasi menurut *ground truth***):
  ```
  Pada replay (padanan per siklus probe):
      E = ( Σ_k Σ_i  w_aktif(i, k) · GT_deg(i, k) ) / ( Σ_k Σ_i  w_aktif(i, k) )
  Pada fase aktif (berbobot koneksi baru per kelompok):
      E = ( Σ_k Σ_i  λ_i(k) · GT_deg(i, k) ) / ( Σ_k Σ_i  λ_i(k) )
  ```
- **Kapasitas tertahan `U`** (porsi kapasitas **jalur yang sebenarnya SEHAT**
  menurut *ground truth*, namun **sedang dievakuasi** oleh kebijakan):
  ```
  U = ( Σ_k Σ_i  c_i · 1{GT_deg(i, k) == 0} · 1{status_kebijakan(i, k) == DIEVAKUASI} )
      / ( Σ_k Σ_i  c_i · 1{GT_deg(i, k) == 0} )
  ```
- **Frekuensi rekonfigurasi `F`** (Subbab 2.7.4):
  ```sql
  -- Memisahkan F dari transisi status dan F dari pembaruan bobot loop lambat
  SELECT strftime('%Y-%m-%dT%H', ts_utc) AS hour_utc,
         scenario,
         SUM(CASE WHEN trigger_kind = 'STATUS_TRANSITION' THEN 1 ELSE 0 END) AS f_status_per_h,
         SUM(CASE WHEN trigger_kind = 'SLOW_LOOP_WEIGHT'  THEN 1 ELSE 0 END) AS f_slowloop_per_h
  FROM decision_log
  WHERE mode = 'active' OR scenario IN ('B','C','D','E')
  GROUP BY hour_utc, scenario;
  ```

---

## 7. Kualitas data dan ekspor peneliti

| Situasi | Penanda di JSONL / indeks | Aturan analisis |
|---|---|---|
| Siklus terlambat | `cusum_sample.late = true` | tetap dipakai, dicatat proporsinya |
| Galat koneksi manajemen | record `error` + `incident` `BLIND` | tidak dipakai menghitung LLR; celah tidak diinterpolasi |
| Ambang usang | `threshold_update.stale = true` | segmen ditandai saat analisis |
| Config berubah | `config_version` berbeda | segmen wajib dipisah antar-eksperimen |

Ekspor peneliti dapat langsung membaca berkas **JSONL** (kompatibel dengan
`analyze_baseline.py` dan `analyze_periodicity.py` pada `Kolektor_Baseline/`),
atau mengekspor hasil agregasi ke CSV/Parquet dengan menyertakan
`config_version` dan hash SHA-256.

---

## Cek pemahaman

1. Mengapa berkas JSONL append-only dipilih sebagai penyimpanan primer di
   sistem ini, bukan langsung menulis semua sampel ke basis data relasional?
2. Bagaimana cara mencegah dua proses menulis ke berkas JSONL yang sama secara
   bersamaan?
3. Berapa jumlah record `probe` per hari pada `Δt = 6 s` dengan 3 WAN dan
   `M = 2` target?
4. Mengapa perhitungan `E` dan `U` memerlukan label *ground truth* 60 detik
   berikutnya, bukan hanya membaca kolom `status` dari kontroler?
5. Bagaimana `L` (*rerata umur koneksi*) dihitung dari record `connection_stock`
   dan `mangle`?
