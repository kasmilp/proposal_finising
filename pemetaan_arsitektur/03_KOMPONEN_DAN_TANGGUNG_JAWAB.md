# 03. Komponen dan Tanggung Jawab

> Satu komponen = satu alasan untuk berubah. File ini mendefinisikan kontrak tiap
> komponen (C1–C14): **masukan, proses, keluaran, state, dan mode gagal**. Detail
> urutan ada di `04_ALUR_DATA_DAN_KONTROL.md`; detail skema berkas JSONL dan
> indeks analitik di `05_MODEL_DATA_DAN_SKEMA.md`.

---

## 1. Tabel master

| ID | Komponen | Lapisan | Masukan | Keluaran | State yang dipegang |
|---|---|---|---|---|---|
| C1 | Scheduler & clock | L2 | konfigurasi `Δt ≈ 6 s`, waktu NTP | tiket siklus `siklus_k` | `siklus_k` terakhir |
| C2 | Probe runner | L2 | daftar antarmuka WAN & `M = 2` target | record `probe` (`rtt_ms`, `success`, `bad`) | jendela median bergulir `W = 900 s` |
| C3 | Observation model | L2 | vektor `bad` (`M` target per jalur) | `pola_y`, `llr` | tabel LLR per jalur (hasil kalibrasi berlabel `q0`) |
| C4 | CUSUM engine | L3 | `llr`, `status`, ambang `(h↓, h↑)` | `S_down`, `S_up`, sinyal transisi | `S_down`, `S_up`, `status`, `last_transition_k` |
| C5 | Threshold policy | L3 | `λ`, `L`, `G`, `H`, `ν`, `β(H)`, `D↓/D↑`, config | `(h_down, h_up)` aktif + versi | ambang aktif per jalur |
| C6 | Action mapper | L3 | status semua jalur (`FO`, `SL-A`, `SL-B`) | `w_target[i]`, `redirects` | — (fungsi murni) |
| C7 | Quantizer `Q_N` | L3 | `w_target`, `bucket_map` lama | `bucket_map` baru, `remap_count`, `bucket_delta` | — (fungsi murni) |
| C8 | Safety supervisor | L4 | `bucket_map` baru + konteks | keputusan izin/tolak | penghitung galat, `frozen`, state rollback |
| C9 | Actuator adapter | L4 | diff `bucket_map` | hasil tulis `new-routing-mark` + baca-balik | koneksi API-SSL (`librouteros`), mode (`shadow`/`active`) |
| C10 | Store | L5 | semua event & observasi | berkas JSONL append-only + query | berkas sesi JSONL (`InstanceLock`) + checkpoint/indeks opsional |
| C11 | Slow-loop estimator | L5 | `connection_stock` (`total`/`by_mark`), mangle `new`, `/interface` | `λ`, `L = K/λ`, `G`, `H(t)`, `β(H)` | estimasi terakhir (tiap 120 s) |
| C12 | Audit & metrics | L5 | rekaman JSONL + label *ground truth* 60 s | `E`, `U`, `F`, tunda evakuasi/pemulihan, alarm palsu | agregat per jam & per skenario (`A`–`E`) |
| C13 | Ops API & dashboard | L5 | query HTTP (LAN manajemen) | JSON/HTML | sesi, flag `frozen`/rollback |
| C14 | Config manager | semua | `config/site.yaml` + env | konfigurasi berversi tervalidasi | versi aktif & hash |

---

## 2. C1 — Scheduler & clock

**Tanggung jawab.** Membangunkan siklus probe pada interval `Δt ≈ 6 s` (mengikuti
eksekusi 6 `/ping` berurutan per siklus pada `Kolektor_Baseline/collector.py`),
menjaga `siklus_k` monotonik, dan mencegah dua siklus berjalan tumpang-tindih.

**Proses.**

- Memakai jam monotonik (`time.monotonic()`) untuk penjadwalan interval; waktu
  dinding UTC (`ts_utc` ISO-8601) dicatat sebagai metadata pelaporan.
- Jika satu siklus melebihi `Δt` (misalnya karena timeout `/ping` pada satu
  jalur), siklus berikutnya tidak ditumpuk paralel melainkan dijadwalkan setelah
  siklus berjalan selesai, dan siklus ditandai `late = true`.
- Menjaga proses tunggal per direktori melalui `InstanceLock`
  (`logs/collector.lock`, seperti `collector.py` baris 191–260).

**Mode gagal.**
- Jam dinding mundur / lonjakan NTP → urutan CUSUM tetap utuh karena berbasis
  `siklus_k` dan `time.monotonic()`.
- Siklus macet > `3Δt` → alarm `LOOP_STALLED`; loop lambat tetap dapat berjalan
  secara independen.

---

## 3. C2 — Probe runner

**Tanggung jawab.** Memerintahkan router produksi menjalankan `/ping` satu paket
(`count=1`) ke `M = 2` target publik (`1.1.1.1` dan `8.8.8.8`) melalui setiap
antarmuka WAN (`ether3-ISP-C` untuk `FO`, `ether1-ISP-A` untuk `SL-A`,
`ether2-ISP-B` untuk `SL-B`) via **RouterOS API-SSL** (`librouteros`), lalu
menghitung penanda biner `bad` (Persamaan 1).

**Proses (selaras `collector.py` baris 469–510 dan Subbab 2.5.3).**

1. Untuk setiap antarmuka WAN dan setiap target `g ∈ {1..M}`, panggil:
   `/ping address=<target> count=1 interface=<wan>` melalui koneksi API-SSL
   read-only (`ctrl-ro`).
2. Ekstrak `success = (received > 0)` dan `rtt_ms` (hasil parsing durasi
   RouterOS `time`/`avg-rtt`/`max-rtt`).
3. Hitung median bergulir `med_W(RTT_g)` pada jendela `W = 900 s` terakhir
   (sekitar **150 siklus** pada `Δt = 6 s`, hanya dari sampel berhasil).
4. Tandai `bad` per target sesuai **Persamaan (1)**:
   ```
   b_{k,g} = 1{hilang_{k,g}}  ∨  1{RTT_{k,g} − med_W(RTT_g) > 30 ms}
   ```
5. Terbitkan record `probe` (`ts_utc`, `siklus_k`, `link_id`, `interface`,
   `target`, `rtt_ms`, `success`, `bad`).

**Mode gagal.**
- Koneksi API-SSL ke router putus → catat record `error` (dengan penekanan
  banjir error selama jeda *reconnect* eksponensial 2 s → 60 s, mengikuti pola
  `_note_error` / `_note_recovered` pada `collector.py`), dan tandai siklus
  `invalid` agar CUSUM tidak salah menyimpulkan degradasi ISP dari putusnya
  jalur manajemen.
- Timeout per `/ping` (`ROS_TIMEOUT`, contoh 10 s) → tandai `success = false`
  hanya bila router merespons `received = 0`; bila exception socket/API-SSL,
  perlakukan sebagai galat koneksi manajemen (`probe_fault`), bukan loss ISP.

---

## 4. C3 — Observation model (LLR)

**Tanggung jawab.** Mengubah vektor biner `bad` dari `M = 2` target menjadi pola
`y_k ∈ {00, 10, 01, 11}`, lalu memetakannya ke nilai LLR `ℓ(y_k)` (**Persamaan
2–3**).

**Proses (model dua nilai — acuan utama Tabel 5 & 6 proposal).**

```
q_1(y) = p_1 · 1{y = 11} + (1 − p_1) · q_0(y)                 # Pers. (2)
ℓ(y)   = ln(1 − p_1 + p_1 / q_0(11))     jika y = 11          # Pers. (3)
       = ln(1 − p_1)                     jika y ≠ 11
```

Nilai kalibrasi awal dari 19 sesi baseline (13 Nov s.d. 3 Des 2026, ~106 jam
efektif per jalur, dengan penghalusan Laplace dan `p_1 = 0,25`; **Tabel 5 & 6**
proposal):

| Link ID | Antarmuka | `q_0(11)` | `ℓ(11)` (nat) | `ℓ(lainnya)` (nat) | `D↓` (nat/siklus) | `D↑` (nat/siklus) | Tunda evak (`h=12, Δt=6s`) | Tunda pulih (`h=12, Δt=6s`) |
|---|---|---|---|---|---|---|---|---|
| `SL-A` | `ether1-ISP-A` | `0,00674` | **+3,63** | **−0,288** | `0,71` | `0,26` | `≈ 101 s` | `≈ 276 s` |
| `SL-B` | `ether2-ISP-B` | `0,00606` | **+3,74** | **−0,288** | `0,74` | `0,26` | `≈ 98 s` | `≈ 273 s` |
| `FO` | `ether3-ISP-C` | `0,00005` | **+8,48** | **−0,288** | `1,90` | `0,29` | `≈ 38 s` | `≈ 251 s` |

**Varian pembanding implementasi (Subbab 2.5.3):**
Kolektor baseline juga mendukung model Bernoulli per-bit independen dengan tiga
nilai LLR (`b ∈ {0, 1, 2}`):
`ℓ(b) = b·ln(q_{1,b}/q_{0,b}) + (M − b)·ln((1 − q_{1,b})/(1 − q_{0,b}))`.
Seluruh keluaran mencatat `llr_mode` (`two_value` atau `bernoulli_bit`) agar
replay dan analisis tidak tercampur.

**Kontrak.** Fungsi murni `llr = f(y_k, LLR_TABLE[link_id])`. `q_0` **hanya**
diperbarui melalui kalibrasi berlabel (bukan otomatis di loop lambat).

**Mode gagal.**
- Pola tidak dikenal atau `M` berubah tanpa pembaruan tabel LLR → tolak
  konfigurasi saat start oleh C14.

---

## 5. C4 — CUSUM engine

**Tanggung jawab.** Mengakumulasi bukti degradasi (`S↓`) dan bukti pemulihan
(`S↑`) per jalur serta mendeteksi pelanggaran ambang (**Persamaan 4**).

**Proses (per jalur per siklus, selaras Subbab 2.5.3):**

```
# Pembaruan statistik CUSUM dua arah — Pers. (4)
S_down = max(0.0, S_down + llr)
S_up   = max(0.0, S_up   - llr)

# Aturan transisi status (dengan reset KEDUA statistik)
jika status == SEHAT dan S_down >= h_down:
    status = DIEVAKUASI
    S_down = 0.0
    S_up   = 0.0
    emit TRANSITION(SEHAT -> DIEVAKUASI)

jika status == DIEVAKUASI dan S_up >= h_up:
    status = SEHAT
    S_down = 0.0
    S_up   = 0.0
    emit TRANSITION(DIEVAKUASI -> SEHAT)
```

> **Catatan matematis penting:**
> 1. Pada arah pemulihan, bukti pemulihan adalah `ln(q_0(y)/q_1(y)) = −ℓ(y)`,
>    sehingga `S↑` menjumlahkan `−ℓ(y_k)` (nilainya positif `+0,288` saat sampel
>    baik `y ≠ 11` dan turun tajam saat muncul `y = 11`).
> 2. Sesuai Subbab 2.5.3 `proposal_baru.docx`, **kedua statistik `S↓` dan `S↑`
>    direset ke nol** setiap kali terjadi transisi (baik `SEHAT → DIEVAKUASI`
>    maupun `DIEVAKUASI → SEHAT`), sehingga residu statistik arah sebelumnya
>    tidak memicu transisi balik seketika.

**State.** `S_down`, `S_up`, `status`, `last_transition_k`, `threshold_version`.

**Mode gagal.**
- Restart kontroler → pulihkan state terakhir dari checkpoint / ekor JSONL di
  `Store`; jika tidak tersedia, mulai `S_down = 0`, `S_up = 0`,
  `status = TIDAK_DIKETAHUI` dan tahan penulisan router hingga `k` siklus valid.
- `NaN`/`inf` pada LLR → buang siklus, alarm `BAD_INPUT`.

---

## 6. C5 — Threshold policy

**Tanggung jawab.** Menghitung pasangan ambang adaptif `(h↓*, h↑*)` per jalur
dari fungsi objektif konsekuensi keputusan per-koneksi dan *headroom*
(**Persamaan 6–9**, Subbab 2.5.4).

> **Catatan satuan (Subbab 2.5.4):** Biaya pada fungsi objektif dinyatakan dalam
> **koneksi-detik** (keterlambatan evakuasi / pemulihan salah) dan
> **kapasitas-detik** (kapasitas jalur sehat yang tertahan), bukan satuan uang.
> Karena ambang hanya bergantung pada **rasio** `C_salah / C_tunda`, skala
> absolut saling membatalkan di dalam logaritma.

**Masukan (dari loop lambat C11 dan kalibrasi C3/C14):**
- `λ`: laju kedatangan koneksi baru (koneksi/detik).
- `L`: rerata umur koneksi (detik), diestimasi dengan **Hukum Little `L = K / λ`**.
- `G`: estimasi sisa durasi episode degradasi (detik) dari riwayat episode pada
  jendela bergerak; lama paparan rata-rata didekati `E[min(L, G)] ≈ L·G / (L + G)`.
- `H(t)` dan `β(H)`: fraksi *headroom* jalur sehat dan bobot kelangkaan
  kapasitas (**Persamaan 7**):
  ```
  H(t) = max(0, (C_sehat(t) − B(t)) / C_sehat(t))
  β(H) = β_0 / (H + ε_H)
  ```
  dengan `β_0 > 0` dikunci sejak kalibrasi (*Simulation Prototyping*) dan
  `ε_H > 0` konstanta pengaman agar `β(H)` tetap berhingga saat `H → 0`.
- `c_i`, `w_i`: kapasitas jalur `i` dan porsi bobot jalur `i` (untuk jalur yang
  sedang `DIEVAKUASI`, `w_i` pada Pers. 9 menggunakan porsi bobot pasca-pemulihan).
- `D↓, D↑`: divergensi Kullback–Leibler per jalur (Tabel 6).
- `ν↓, ν↑`: laju kejadian perubahan nyata (per detik) pada jendela bergerak,
  dibatasi di bawah oleh lantai `ν_min > 0` agar logaritma selalu terdefinisi.
- `τ_fp` (didekati tunda pemulihan rata-rata), `τ_ev` (jendela paparan sebelum
  evakuasi ulang), batas operasional `[h_min, h_max]`.

**Proses (Persamaan 8–9):**

```
h_down_raw(i) = ln( (β(H) · c_i · τ_fp · D_down) / (ν_down · Δt^2 · λ · w_i · E[min(L, G)]) )
h_up_raw(i)   = ln( (λ · w_i · τ_ev · E[min(L, G)] · D_up) / (ν_up · Δt^2 · β(H) · c_i) )

h_down(i)     = clamp(h_down_raw(i), h_min, h_max)
h_up(i)       = clamp(h_up_raw(i),   h_min, h_max)
```

- Saat `H` besar (kapasitas melimpah) → `β(H)` kecil → `h↓` turun dan `h↑` naik
  (pemulihan hati-hati, asimetri membesar).
- Saat `H` menipis (jam sibuk, mis. beban mendekati kapasitas FO) → `β(H)`
  membesar → `h↓` naik dan `h↑` turun secara otomatis sehingga kapasitas sehat
  tidak lama tertahan.
- Catatan: rasio asimetri tetap `×2, ×4, ×8` pada Tabel 7 proposal digunakan
  sebagai **analisis sensitivitas pembanding** pada kurva `E–U`, bukan batas
  keras (*cap*) bagi rumus adaptif di atas.

**Keluaran.** Record `threshold_update` (`threshold_version`, `h_down`, `h_up`
per jalur, parameter pembentuk, `config_version`, `stale`).

**Mode gagal.**
- Estimasi loop lambat belum tersedia / gagal → pertahankan versi ambang
  terakhir yang sah dan tandai `stale = true`.
- Argumen logaritma `≤ 0` → dicegah oleh `ε_H > 0`, `ν_min > 0`, dan `clamp` ke
  `[h_min, h_max]` disertai alarm `THRESHOLD_CLAMPED`.

---

## 7. C6 — Action mapper (sadar SRLG)

**Tanggung jawab.** Menerjemahkan status ketiga jalur (`FO`, `SL-A`, `SL-B`)
menjadi vektor bobot target `w_target` (Subbab 2.5.5).

**Proses.** Fungsi murni `w_target = g(status[], w_nominal[], srlg[])`:

```
jika semua jalur berstatus DIEVAKUASI:
    kembalikan w_nominal                    # tidak ada alternatif lebih baik

w_target = salin(w_nominal)
untuk setiap i dengan status[i] == DIEVAKUASI:
    porsi = w_target[i]
    w_target[i] = 0
    kandidat = [j untuk j jika status[j] != DIEVAKUASI dan srlg[j] != srlg[i]]
    jika kandidat kosong:                   # mis. FO & satu LEO dievakuasi
        kandidat = [j untuk j jika status[j] != DIEVAKUASI]
    bagikan porsi ke kandidat secara proporsional terhadap w_nominal[j]
```

**Keluaran.** `w_target` (`Σ w_target = 1`) dan daftar `redirects` untuk audit.

**Mode gagal.**
- Konfigurasi SRLG tidak lengkap → ditolak oleh C14 saat start (*fail closed*).
- `TIDAK_DIKETAHUI` diperlakukan sebagai `SEHAT` sementara (`provisional = true`,
  ADR-08) tanpa memicu penulisan hingga data valid.

---

## 8. C7 — Quantizer `Q_N` (minimal remap)

**Tanggung jawab.** Menguantisasi `w_target` menjadi `N` kelompok hash dan
memilih pemetaan `m(t)` dengan jumlah kelompok berpindah paling kecil
(**Persamaan 10**, Subbab 2.5.5).

**Proses:**

```
n_i = Q_N(w_i) dengan metode sisa terbesar (Hamilton), Σ_i n_i = N
m(t) = argmin_{m : |m^{-1}(i)| = n_i}  Σ_{j=1..N} 1{ m_j ≠ m_j(t^-) }
```

1. Hitung jumlah target kelompok `n_i` per jalur dengan metode sisa terbesar
   (*largest remainder*) dan aturan *tie-break* deterministik (`FO`, `SL-A`,
   `SL-B`).
2. Pertahankan semua kelompok `j` yang jalur lamanya `i = m_j(t^-)` masih
   memiliki kuota `n_i` (`min(c_i, n_i)` kelompok tetap).
3. Kelompok kelebihan dari jalur yang berkurang kuotanya dialihkan langsung ke
   jalur yang bertambah kuotanya. Jumlah remap pasti minimum:
   `remap_count = N − Σ_i min(c_i, n_i)`.

**Keluaran.** `bucket_map` baru (panjang `N`), `remap_count`, `bucket_delta`.

**Mode gagal.**
- Perubahan `N` saat runtime → dilarang (butuh jendela pemeliharaan dan
  penyelarasan aturan mangle `per-connection-classifier N/j` di router).
- `bucket_map` lama tidak ditemukan → rekonstruksi dari router melalui
  `/ip/firewall/mangle/print`; jika gagal, gunakan peta nominal dengan
  `cold_start = true`.

---

## 9. C8 — Safety supervisor

**Tanggung jawab.** Gerbang validasi terakhir sebelum aktuator menulis ke
router. Menegakkan invarian S1–S7.

| # | Pemeriksaan | Aksi bila gagal |
|---|---|---|
| S1 | `len(bucket_map) == N`, semua `link_id` valid | tolak, alarm `INVALID_MAP` |
| S2 | Setiap jalur `DIEVAKUASI` memiliki bobot 0 dan tujuannya menghormati SRLG (kecuali semua dievakuasi) | tolak |
| S3 | `remap_count ≤ remap_max_per_cycle` | tunda atau pecah per siklus |
| S4 | Laju tulis `write_rate` ≤ batas per menit/jam | tahan tulis, alarm `WRITE_STORM` |
| S5 | Mode `shadow` (atau skenario bukan `D`) tidak pernah menulis ke router produksi | paksa no-op (`write = false`) |
| S6 | Perubahan konfigurasi pada mode `active` sudah memiliki `approved_by` | tolak sampai disetujui operator |
| S7 | Status sistem `DEGRADED` (galat API-SSL berulang) atau `FROZEN` (pause / disk penuh) | tolak tulis normal; izinkan hanya rollback aman |

**State.** Penghitung galat berurutan, timestamp tulis terakhir, flag `frozen`.

---

## 10. C9 — Actuator adapter

**Tanggung jawab.** Satu-satunya komponen yang memegang kredensial tulis
(`ctrl-rw`, hak terbatas pada aturan mangle PCC) dan mengeksekusi perubahan
pemetaan kelompok.

**Proses.**

```
diff = bandingkan(bucket_map_lama, bucket_map_baru)
jika diff kosong: return NO_CHANGE
jika mode == shadow: catat(diff) ke JSONL; return SHADOW_LOGGED
kirim /ip/firewall/mangle/set (ubah new-routing-mark per kelompok dalam diff)
baca balik /ip/firewall/mangle/print → verifikasi == bucket_map_baru
catat decision_log (write, remap_count, latency_ms, verify_ok)
```

**Adapter yang didukung (Tabel 3 & Subbab 2.5.5):**

| Adapter | Target | Mekanisme aktual |
|---|---|---|
| `routeros_apissl` | MikroTik RB1100AHx4 (RouterOS 7.22.2) | **`librouteros ≥ 3.2`** over **RouterOS API-SSL (port 8729)**: `/ip/firewall/mangle/print` & `/ip/firewall/mangle/set` (mengubah `new-routing-mark` aturan `per-connection-classifier N/j`) |
| `nftables` | Host Linux (Server Controller / segmen uji) | Pembaruan peta `nft` (`jhash` / `numgen`) ke tanda rute untuk validasi pembanding independen terhadap merek perangkat |
| `null` | Replay offline / mode bayangan | Tidak menulis ke perangkat; mencatat keputusan ke JSONL |

> **Mengapa tidak ada adapter `routeros_rest`?** Verifikasi pra-penelitian
> (Subbab 2.3.1 & Tabel 3) memastikan REST API tidak dapat diakses dari luar
> jaringan manajemen router; seluruh komunikasi yang terverifikasi berjalan
> stabil memakai RouterOS API-SSL port 8729 (`librouteros`).

**Mode gagal.**
- Gagal autentikasi / hak ditolak (`TrapError` API-SSL) → jangan ulangi; alarm
  `AUTH_FAIL` / `PERM_FAIL`.
- Timeout / socket putus → retry terbatas (3× backoff 100/300/900 ms); jika
  tetap gagal, pertahankan *last-known-good* / rollback.
- Baca-balik tidak cocok → rollback ke peta sebelumnya + alarm `VERIFY_MISMATCH`.

---

## 11. C10 — Store

**Tanggung jawab.** Menyimpan seluruh deret waktu pengamatan dan keputusan
secara append-only agar setiap keputusan dapat diaudit dan direproduksi.

**Penyimpanan primer (selaras Tabel 3, Subbab 2.5.2, dan `collector.py`):**
- **Berkas JSONL** per sesi (`<tag>_<router>_<YYYYMMDD_HHMMSS>_p<pid>.jsonl`,
  mode pembukaan eksklusif `x`, flush setiap baris) dengan format seragam
  `{ts_utc, site, router, kind, data}` untuk jenis record `meta`, `probe`,
  `connection_stock`, `mangle`, `interface`, `resource`, `route`, `cusum_sample`,
  `threshold_update`, `decision_log`, `bucket_map_event`, `incident`,
  `config_version`, dan `error`.
- **Checkpoint state ringan** (`state/runtime_state.json`, tulis atomik rename)
  untuk pemulihan cepat `S↓`, `S↑`, `status`, dan `bucket_map` saat restart.
- **Indeks analitik opsional** (SQLite WAL / pandas / Parquet) yang dibangun
  dari JSONL untuk keperluan query SQL cepat pada dashboard dan analisis Bab II.

**Mode gagal.**
- Disk penuh / gagal flush JSONL → hentikan penulisan ke router (`FROZEN`, tidak
  boleh ada aksi tanpa jejak) + alarm `STORE_FULL`.
- Berkas sesi korup / terpotong → lock tunggal `collector.lock` mencegah
  penulisan serentak; pemulihan replay melewati baris tak utuh terakhir dan
  mencatat peringatan.

---

## 12. C11 — Slow-loop estimator

**Tanggung jawab.** Mengestimasi parameter operasional pada **loop lambat setiap
`T_slow = 120 s` (2 menit)** (selaras Subbab 2.3.5, 2.5.6, Tabel 4, dan
`INTERVAL_CONNECTIONS = 120` pada `collector.py`).

| Parameter | Cara estimasi aktual (Subbab 2.5.6 & Tabel 4) | Sumber API-SSL |
|---|---|---|
| `K` (stok koneksi) | `total` dan `by_mark` dari snapshot tabel koneksi | `/ip/firewall/connection/print` (tiap 120 s) |
| `λ` (laju koneksi baru) | Selisih penghitung paket (`Δpackets / Δt_slow`) aturan mangle `connection-state=new` per kelompok | `/ip/firewall/mangle/print` |
| `L` (rerata umur koneksi) | **Hukum Little: `L = K / λ`** (Little, 1961) | turunan `K` dan `λ` |
| `G` (durasi degradasi) | Rerata/median durasi episode degradasi pada jendela bergerak historis | riwayat episode JSONL |
| `B(t)`, `H(t)` | Beban trafik agregat dari selisih counter byte antarmuka WAN sehat dibagi kapasitas agregat `C_sehat(t)` (Pers. 7) | `/interface/print` + `capacity_mbps` |
| `β(H)` | `β_0 / (H + ε_H)` (Pers. 7) | turunan `H(t)` |
| `ν↓, ν↑` | Laju episode degradasi & pemulihan pada jendela bergerak, dengan lantai `ν_min` | riwayat episode JSONL |

**Aturan ketat:** loop lambat **tidak** memperbarui `q_0` dan **tidak** mengubah
status jalur.

**Mode gagal.**
- `/ip/firewall/connection/print` timeout (tabel koneksi padat) → pertahankan
  estimasi terakhir, tandai `stale = true`, jangan ubah ambang aktif.
- Lonjakan sesaat pada `λ` → haluskan dengan median bergulir sebelum memanggil C5.

---

## 13. C12 — Audit & metrics

**Tanggung jawab.** Menghitung metrik evaluasi `E`, `U`, `F`, tunda evakuasi,
tunda pemulihan, dan alarm palsu untuk semua skenario `A`–`E` (Tabel 7, Subbab
2.6.4, dan Subbab 2.7.1–2.7.5).

**Definisi operasional (selaras Tabel 7, Subbab 2.6.4, & Subbab 2.7.4):**

| Metrik | Definisi operasional yang benar | Catatan implementasi |
|---|---|---|
| **`E` (paparan)** | Porsi koneksi baru (atau siklus probe pada replay sebagai padanannya) yang dikirim ke **jalur yang teridentifikasi terdegradasi menurut *ground truth* jendela 60 detik berikutnya** | Dihitung dengan menyandingkan bobot/kelompok aktif kebijakan `w_i(k)` terhadap label degradasi empiris `I_deg(i, k)` berbasis keburukan seluruh target dalam 60 s berikutnya |
| **`U` (kapasitas tertahan)** | Porsi kapasitas **jalur yang sebenarnya SEHAT** (menurut *ground truth*) tetapi **sedang dievakuasi/ditahan** oleh kebijakan | Berbeda dari *headroom* `H`; mengukur biaya konservatisme kebijakan yang terlalu lambat memulihkan jalur sehat |
| **`F` (frekuensi rekonfigurasi)** | Jumlah perubahan pemetaan per jam | Pada replay: jumlah transisi status per jam (padanan 1 perubahan pemetaan). Pada fase aktif: transisi status **dan** remap dari pembaruan bobot loop lambat dilaporkan **terpisah** (Subbab 2.7.4) |
| **Tunda evakuasi** | `t_evakuasi_kebijakan − t_awal_episode_degradasi` | Hanya dihitung pada episode degradasi berlabel |
| **Tunda pemulihan** | `t_pulih_kebijakan − t_akhir_episode_degradasi` | Hanya dihitung pada episode berlabel |
| **Alarm palsu** | Evakuasi yang terjadi di luar episode degradasi nyata (laju per jam) | Diverifikasi pada rekaman bersih (seperti Tabel 11) |
| **QoS sisi klien** | Delay, jitter, packet loss, throughput dari klien uji (`PC1`) | Diukur serentak/blok seimbang (`ping`, `iperf3`, `speedtest-cli`) |

**Mode gagal.**
- Celah data (router putus / kontroler mati) → **jangan diinterpolasi**; catat
  fraksi cakupan `coverage` per jam.

---

## 14. C13 — Ops API & dashboard

**Tanggung jawab.** Menyediakan pemantauan dan kendali aman bagi operator di LAN
manajemen.

**Fitur minimum.** Status tiap jalur (`FO`, `SL-A`, `SL-B`: `SEHAT` /
`DIEVAKUASI` / `TIDAK_DIKETAHUI`), nilai `S↓/S↑` terkini, ambang aktif `(h↓, h↑)`
+ `threshold_version`, `bucket_map` aktif, mode (`shadow`/`active`/`paused`),
tombol **Pause**, tombol **Rollback ke nominal**, ekspor JSONL/CSV, kesehatan
koneksi API-SSL, dan daftar alarm.

**Batas.** Dashboard tidak menerima perintah mentah RouterOS; aksi rollback
mengubah state target di kontroler dan tetap melewati C8 → C9.

---

## 15. C14 — Config manager

**Tanggung jawab.** Memuat, memvalidasi, dan memberi versi (`config_version` +
hash SHA-256) atas berkas `config/site.yaml`.

**Validasi wajib.** `Σ nominal_weight == 1`, setiap jalur memiliki `interface`,
`srlg`, dan `capacity_mbps`, `N ≥ 3`, tabel LLR sesuai `M`, `h_min < h_max`,
`ε_H > 0`, `ν_min > 0`, target probe tidak kosong, dan kredensial hanya berupa
referensi variabel environment (tidak ada password literal).

**Mode gagal.**
- Konfigurasi tidak valid → **tolak start (*fail closed*)** dan cetak seluruh
  daftar galat validasi.

---

## Cek pemahaman

1. Mengapa `S↓` dan `S↑` **keduanya** direset ke nol saat terjadi transisi
   status pada C4?
2. Jelaskan perbedaan definisi metrik `U` (kapasitas tertahan) dan parameter
   `H` (*headroom*) agar keduanya tidak tertukar.
3. Bagaimana C11 mengestimasi rerata umur koneksi `L` dari data RouterOS tanpa
   harus melacak timestamp awal setiap koneksi secara individual?
4. Mengapa C12 memisahkan pelaporan `F` antara transisi status dan remap dari
   pembaruan bobot loop lambat pada fase aktif?
5. Apa yang harus dilakukan C10 apabila disk penyimpanan JSONL penuh saat mode
   aktif sedang berjalan?
