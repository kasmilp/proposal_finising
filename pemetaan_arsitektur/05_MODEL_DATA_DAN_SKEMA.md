# 05. Model Data dan Skema

> CUSUM bergantung pada **urutan** pengamatan, dan setiap tulis harus dapat
> diaudit. Karena itu penyimpanan bukan sekadar log: ia adalah bagian arsitektur.

---

## 1. Prinsip penyimpanan

| Prinsip | Konsekuensi desain |
|---|---|
| Urutan itu penting | setiap baris punya `cycle_k` monotonik + `t_mono` |
| Keputusan harus dapat diulang | sampel mencatat `config_version` dan `threshold_version` |
| Audit tanpa celah | jumlah `write=true` di `decision_log` = jumlah tulis aktual |
| Retensi berbeda per data | sampel probe besar & pendek; keputusan kecil & panjang |
| Satu penulis | loop cepat menulis; dashboard hanya membaca |

**Mesin:** SQLite (mode WAL) untuk fase penelitian. Jika volume melebihi
kapasitas, skema yang sama dipindahkan ke InfluxDB/TimescaleDB tanpa mengubah
kontrak komponen; `Store` adalah satu-satunya yang perlu diubah.

---

## 2. Skema tabel

```sql
-- 1. Sampel probe (satu baris per jalur per siklus)
CREATE TABLE probe_sample (
    cycle_k           INTEGER NOT NULL,
    link_id           TEXT    NOT NULL,      -- WAN1 | WAN2 | WAN3
    t_mono            REAL    NOT NULL,
    t_utc             TEXT    NOT NULL,
    rtt_ms            REAL,
    loss              INTEGER NOT NULL,      -- 0/1
    bad               INTEGER NOT NULL,      -- 0/1
    y                 TEXT,                  -- '00','10','01','11'
    llr               REAL,
    s_down            REAL,
    s_up              REAL,
    status            TEXT    NOT NULL,      -- SEHAT | DIEVAKUASI | TIDAK_DIKETAHUI
    h_down            REAL,
    h_up              REAL,
    threshold_version INTEGER NOT NULL,
    config_version    INTEGER NOT NULL,
    late              INTEGER NOT NULL DEFAULT 0,
    PRIMARY KEY (cycle_k, link_id)
);

-- 2. State CUSUM terakhir (satu baris per jalur; dipulihkan saat restart)
CREATE TABLE cusum_state (
    link_id           TEXT PRIMARY KEY,
    s_down            REAL NOT NULL,
    s_up              REAL NOT NULL,
    status            TEXT NOT NULL,
    last_transition_k INTEGER,
    updated_at        TEXT NOT NULL
);

-- 3. Riwayat ambang (ditulis loop lambat)
CREATE TABLE threshold_history (
    version           INTEGER PRIMARY KEY AUTOINCREMENT,
    computed_at       TEXT NOT NULL,
    h_down            REAL NOT NULL,
    h_up              REAL NOT NULL,
    asymmetry         REAL NOT NULL,          -- h_up / h_down
    lambda_lps        REAL,
    l_median_s        REAL,
    g_s               REAL,
    headroom          REAL,
    beta_h            REAL,
    stale             INTEGER NOT NULL DEFAULT 0,
    config_version    INTEGER NOT NULL
);

-- 4. Riwayat peta bucket
CREATE TABLE bucket_map_history (
    cycle_k           INTEGER NOT NULL,
    link_id           TEXT NOT NULL,
    bucket            INTEGER NOT NULL,
    PRIMARY KEY (cycle_k, bucket)
);

-- 5. Log keputusan (satu baris per transisi / tulis)
CREATE TABLE decision_log (
    id                INTEGER PRIMARY KEY AUTOINCREMENT,
    cycle_k           INTEGER NOT NULL,
    t_mono            REAL NOT NULL,
    t_utc             TEXT NOT NULL,
    mode              TEXT NOT NULL,          -- shadow | active
    write             INTEGER NOT NULL,       -- 0/1
    statuses          TEXT NOT NULL,          -- JSON {"WAN1":"SEHAT",...}
    remap_count       INTEGER NOT NULL,
    bucket_delta      TEXT,                   -- JSON daftar bucket pindah
    weight_target     TEXT,                   -- JSON bobot sebelum kuantisasi
    latency_ms        REAL,
    http_status       INTEGER,
    verify_ok         INTEGER,
    rollback          INTEGER NOT NULL DEFAULT 0,
    reason            TEXT,                   -- TRANSITION | ROLLBACK | MANUAL | FALLBACK
    config_version    INTEGER NOT NULL,
    threshold_version INTEGER NOT NULL
);
CREATE INDEX idx_decision_cycle ON decision_log(cycle_k);

-- 6. Statistik koneksi (loop lambat)
CREATE TABLE connection_stats (
    t_utc             TEXT NOT NULL,
    link_id           TEXT NOT NULL,
    new_conn_rate     REAL,                   -- lambda (per detik)
    active_count      INTEGER,
    age_median_s      REAL,                   -- L
    bytes_rate        REAL,
    capacity_mbps     REAL,
    utilization       REAL,
    headroom          REAL,                   -- H
    PRIMARY KEY (t_utc, link_id)
);

-- 7. Agregat metrik per jam (diisi audit)
CREATE TABLE metrics_hourly (
    hour_utc          TEXT PRIMARY KEY,
    scenario          TEXT NOT NULL,          -- A | B | C | D | E
    e_exposure        REAL,
    u_unused          REAL,
    f_reconfig        INTEGER,
    evac_delay_s      REAL,
    recover_delay_s   REAL,
    false_alarms      INTEGER,
    qos_delay_ms      REAL,
    qos_loss          REAL,
    qos_throughput    REAL,
    coverage          REAL                     -- porsi jam dengan data valid
);

-- 8. Insiden (label kebenaran untuk tunda & alarm palsu)
CREATE TABLE incident (
    id                INTEGER PRIMARY KEY AUTOINCREMENT,
    link_id           TEXT NOT NULL,
    kind              TEXT NOT NULL,          -- DEGRADASI | PEMULIHAN | OUTAGE | HUJAN
    t_true_start      TEXT NOT NULL,
    t_true_end        TEXT,
    severity          TEXT,
    source            TEXT,                   -- manual | sensor | log ISP
    notes             TEXT
);

-- 9. Versi konfigurasi
CREATE TABLE config_version (
    version           INTEGER PRIMARY KEY AUTOINCREMENT,
    applied_at        TEXT NOT NULL,
    hash              TEXT NOT NULL,
    payload           TEXT NOT NULL,          -- JSON konfigurasi lengkap
    approved_by       TEXT
);

-- 10. Keadaan runtime (flag mode, freeze, dll.)
CREATE TABLE runtime_state (
    key               TEXT PRIMARY KEY,
    value             TEXT NOT NULL,
    updated_at        TEXT NOT NULL
);
```

---

## 3. Pemetaan ke Tabel 4 proposal

`../pembelajaran_proposal/08_ARSITEKTUR_SISTEM.md` bagian 6 mendaftar kolom inti.
Berikut pemetaannya:

| Kolom proposal | Lokasi di skema |
|---|---|
| `timestamp`, `siklus_k` | `probe_sample.t_utc`, `probe_sample.cycle_k` |
| `link_id` | `probe_sample.link_id` |
| `rtt_ms`, `loss`, `bad` | kolom bernama sama |
| `pola_y`, `llr` | `probe_sample.y`, `probe_sample.llr` |
| `S_down`, `S_up`, `h_down`, `h_up` | `probe_sample.s_down/s_up/h_down/h_up` |
| `status` | `probe_sample.status` |
| `bucket_map` | `bucket_map_history` |
| `laju_baru`, `umur_median`, `headroom` | `connection_stats.new_conn_rate/age_median_s/headroom` |

---

## 4. Retensi dan volume (contoh)

Asumsi: `M=2`, 3 jalur, `Δt=2,3 s` → ~2,6 juta baris probe/hari jika satu baris
per jalur per siklus. Itu perlu dikelola.

| Tabel | Retensi | Perkiraan volume | Strategi |
|---|---|---|---|
| `probe_sample` | 14 hari penuh, lalu agregat per menit 1 tahun | besar | partisi per hari; agregasi otomatis |
| `cusum_state` | selamanya (kecil) | 3 baris | — |
| `threshold_history` | 1 tahun | kecil | — |
| `bucket_map_history` | 30 hari | sedang | hanya simpan saat berubah |
| `decision_log` | selamanya | kecil | — |
| `connection_stats` | 90 hari | sedang | agregat per jam setelahnya |
| `metrics_hourly` | selamanya | kecil | — |
| `incident` | selamanya | kecil | — |

**Optimasi penting:** `bucket_map_history` hanya ditulis **saat peta berubah**
(atau sekali per jam sebagai heartbeat), bukan setiap siklus. Ini menjaga volume
tetap wajar dan sekaligus mencerminkan F.

---

## 5. Rumus metrik dari data

```sql
-- F: jumlah rekonfigurasi nyata per jam
SELECT strftime('%Y-%m-%dT%H', t_utc) AS hour,
       SUM(CASE WHEN write = 1 THEN 1 ELSE 0 END) AS f_reconfig
FROM decision_log
GROUP BY hour;

-- Remap rata-rata per transisi (indikator efisiensi kuantisasi)
SELECT cycle_k, remap_count FROM decision_log WHERE write = 1;

-- Tunda evakuasi: jarak insiden nyata ke keputusan pertama
SELECT i.id,
       (julianday(d.t_utc) - julianday(i.t_true_start)) * 86400.0 AS evac_delay_s
FROM incident i
JOIN decision_log d
  ON d.reason = 'TRANSITION'
 AND d.statuses LIKE '%DIEVAKUASI%'
 AND d.t_utc >= i.t_true_start
WHERE i.kind = 'DEGRADASI'
GROUP BY i.id;
```

`E` dan `U` tidak dapat dihitung hanya dari tabel kontroler: keduanya butuh
**tabel koneksi** (untuk E) dan **kapasitas kontrak** (untuk U). Karena itu
`connection_stats` menyimpan `utilization` dan `headroom` per jalur, dan audit
menggabungkannya dengan `status` pada jendela waktu yang sama.

---

## 6. Kualitas data dan tanda "tidak valid"

| Situasi | Penanda | Efek pada analisis |
|---|---|---|
| Siklus terlambat | `probe_sample.late = 1` | tetap dipakai, dicatat |
| Probe invalid | baris tidak ditulis; `incident` `BLIND` | celah terlihat |
| Ambang usang | `threshold_history.stale = 1` | segmen ditandai |
| Kontroler mati | celah `cycle_k` | dihitung sebagai *downtime*, bukan data |
| Config berubah | `config_version` berbeda | segmen dipisah saat analisis |

**Aturan analisis:** jangan pernah mengisi celah dengan interpolasi diam-diam.
Metrik per jam menyertakan `coverage` (porsi jam dengan data valid) agar pembaca
tahu kualitas klaim.

---

## 7. Ekspor untuk peneliti

| Format | Isi | Kegunaan |
|---|---|---|
| CSV | `probe_sample` per rentang | replay, analisis Python/pandas |
| Parquet | `decision_log` + `metrics_hourly` | analisis cepat, arsip |
| JSON | `bucket_map_history` per transisi | audit visual |
| SQLite | salinan penuh (VACUUM INTO) | reproduksi lengkap |

Ekspor harus menyertakan `config_version` dan hash konfigurasi, sehingga hasil
dapat direproduksi.

---

## Cek pemahaman

1. Mengapa `cycle_k` dan `t_mono` dipakai, bukan hanya `t_utc`?
2. Mengapa `bucket_map_history` tidak ditulis setiap siklus?
3. Mengapa E dan U tidak bisa dihitung hanya dari log keputusan?
4. Apa arti `coverage` pada `metrics_hourly`, dan mengapa penting?
5. Mengapa setiap sampel mencatat `threshold_version`?
