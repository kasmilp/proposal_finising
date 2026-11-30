# 03. Komponen dan Tanggung Jawab

> Satu komponen = satu alasan untuk berubah. File ini mendefinisikan kontrak tiap
> komponen: **masukan, proses, keluaran, state, dan mode gagal**. Detail urutan ada di
> `04_ALUR_DATA_DAN_KONTROL.md`; detail skema data di `05_MODEL_DATA_DAN_SKEMA.md`.

---

## 1. Tabel master

| ID | Komponen | Lapisan | Masukan | Keluaran | State yang dipegang |
|---|---|---|---|---|---|
| C1 | Scheduler & clock | L2 | konfigurasi `Δt`, waktu NTP | tiket siklus `cycle_k` | `cycle_k` terakhir |
| C2 | Probe runner | L2 | daftar target `M`/jalur | `probe_sample[]` | target sehat/terakhir |
| C3 | Observation model | L2 | `probe_sample[]` | `y`, `llr` | tabel LLR |
| C4 | CUSUM engine | L3 | `llr`, status saat ini | `S↓`, `S↑`, sinyal transisi | statistik per jalur |
| C5 | Threshold policy | L3 | biaya, `H`, konfigurasi | `h↓`, `h↑` aktif + versi | ambang terakhir |
| C6 | Action mapper | L3 | status semua jalur | `w_target[l]` | — (murni fungsi) |
| C7 | Quantizer | L3 | `w_target`, `bucket_map` lama | `bucket_map` baru, `remap_count` | — (fungsi murni) |
| C8 | Safety supervisor | L4 | `bucket_map` baru + konteks | keputusan izin/tolak | penghitung galat, state rollback |
| C9 | Actuator adapter | L4 | diff bucket | hasil tulis + baca-balik | koneksi API, mode (shadow/active) |
| C10 | Store | L5 | semua kejadian | query data | basis data SQLite |
| C11 | Slow-loop estimator | L5 | tabel koneksi, kapasitas | `λ, L, G, H, β(H)` | estimasi terakhir |
| C12 | Audit & metrics | L5 | sampel + log keputusan | E, U, F, tunda, alarm | agregat per jam |
| C13 | Ops API & dashboard | L5 | query HTTP | JSON/HTML | sesi, status |
| C14 | Config manager | semua | file konfigurasi | config berversi tervalidasi | versi aktif |

---

## 2. C1 — Scheduler & clock

**Tanggung jawab.** Membangunkan siklus probe pada interval `Δt` (contoh 2,3 s),
menjaga `cycle_k` monotonik, dan mencegah dua siklus berjalan bersamaan.

**Proses.**

- Memakai jam monotonik untuk interval; jam dinding (UTC) hanya dicatat sebagai
  metadata.
- Jika satu siklus melebihi `Δt`, siklus berikutnya **dilewati** (skip), bukan
  dijalankan bersamaan.
- Menandai `missed_cycles` bila terjadi penundaan; audit memakainya untuk
  menilai kualitas data.

**Mode gagal.**
- Jam mundur / NTP melompat → abaikan waktu dinding untuk urutan; gunakan
  `cycle_k`.
- Siklus macet > `3Δt` → alarm `LOOP_STALLED`, slow loop tetap jalan.

---

## 3. C2 — Probe runner

**Tanggung jawab.** Mengukur kondisi tiap jalur: `M` target per jalur, hasil
`rtt_ms` dan `loss`.

**Proses.**

1. Untuk setiap jalur `l` dan target `t`, kirim probe (ICMP/UDP) dengan **source
   per-WAN** atau melalui antarmuka jalur.
2. Catat `rtt_ms`; jika tidak ada balasan dalam timeout, `loss = 1`.
3. Tandai `bad` bila `loss = 1` **atau** `rtt_ms > median_rolling(l) + 30 ms`.
4. Terbitkan `probe_sample{cycle_k, link_id, target_id, rtt_ms, loss, bad}`.

**Parameter contoh.** `M = 2`, timeout 1 s, `Δt ≈ 2,3 s`, median bergulir 30 sampel.

**Mode gagal.**
- Semua target satu jalur gagal berulang (`> K` siklus) → kirim `probe_fault`
  eksplisit, agar CUSUM tidak menyimpulkan degradasi dari kegagalan alat ukur.
- Kontroler tidak bisa menjangkau target → sampel ditandai `invalid`, tidak
  dipakai menghitung LLR.

> **Mengapa `bad` dan bukan RTT mentah?** Model observasi memakai pola biner
> (baik/buruk) per target, sehingga LLR hanya punya dua nilai. Ambang `+30 ms`
> adalah contoh kalibrasi; ganti di konfigurasi sesuai data lapangan.

---

## 4. C3 — Observation model (LLR)

**Tanggung jawab.** Mengubah himpunan `bad` dari `M` target menjadi pola `y`,
lalu menjadi **satu nilai LLR**.

**Proses.**

```
y = bitstring(bad target 1..M)          # contoh M=2: 00, 10, 01, 11
llr = LLR_TABLE[jalur][y]
```

Contoh tabel (dari proposal, nat per siklus):

| Jalur | `ℓ(11)` | `ℓ(lainnya)` |
|---|---|---|
| LEO | +4,40 | −0,288 |
| FO | +5,34 | −0,288 |

**Kontrak.** Fungsi murni: `llr = f(y, LLR_TABLE)`. Tidak menyimpan state.

**Mode gagal.**
- Pola tidak dikenal (mis. `M` berubah tanpa memperbarui tabel) → tolak konfigurasi
  saat start, jangan diam-diam memakai nilai default.
- `M > 2` → tabel harus menyediakan semua `2^M` pola; config manager memvalidasi.

---

## 5. C4 — CUSUM engine

**Tanggung jawab.** Mengakumulasi bukti dan memberi sinyal ketika ambang
dilampaui.

**Proses (per jalur per siklus).**

```
jika status == SEHAT:
    S↓ = max(0, S↓ + llr)
    jika S↓ >= h↓:  transisi ke DIEVAKUASI; S↓ = 0
jika status == DIEVAKUASI:
    S↑ = max(0, S↑ + llr_up)
    jika S↑ >= h↑:  transisi ke SEHAT; S↑ = 0
```

Catatan penting: `llr_up` adalah LLR untuk hipotesis **pemulihan** (tanda
dibalik / tabel terpisah), bukan `llr` degradasi yang sama. Ini menjaga agar
bukti pemulihan tidak dihitung dua kali dengan arah salah.

**State.** `S↓`, `S↑`, `status`, `cycle_k` transisi terakhir, `h↓/h↑` versi aktif.

**Mode gagal.**
- Restart → pulihkan `S↓/S↑/status` dari `Store`; jika tidak ada, mulai `S=0`,
  `status=TIDAK_DIKETAHUI` dan jangan tulis router sampai `k` siklus valid.
- `NaN`/`inf` pada LLR → buang siklus, alarm `BAD_INPUT`.

---

## 6. C5 — Threshold policy

**Tanggung jawab.** Menghitung `h↓` dan `h↑` dari struktur biaya dan headroom,
bukan menebak.

**Masukan.** `λ` (laju koneksi baru), `L` (umur median), `G` (sisa degradasi),
`H` (headroom), `ν` (laju perubahan nyata), `C_salah`, `C_tunda`, `β(H)`, batas
operasional `[h_min, h_max]`.

**Proses (bentuk, bukan angka final).**

```
h↓ = clamp( f(ν, C_salah_evak, C_tunda_evak, β(H)) , h_min, h_max )
h↑ = clamp( f(ν, C_salah_pulih, C_tunda_pulih, β(H)) , h_min, h_max )
```

- Saat `H` besar (kapasitas melimpah) → `h↑` dinaikkan (pemulihan hati-hati),
  asimetri membesar.
- Saat `H` kecil (kapasitas langka) → `β(H)` membesar, `h↑` diturunkan, asimetri
  mengecil agar kapasitas tidak tertahan.
- Rasio asimetri `h↑/h↓` dibatasi pada rentang uji `×2, ×4, ×8`.

**Keluaran.** Pasangan `(h↓, h↑, config_version, computed_at)` disimpan; setiap
sampel mencatat versi ambang yang dipakai, sehingga replay konsisten.

**Mode gagal.**
- Estimasi `λ, L, G, H` tidak tersedia → pakai pasangan ambang terakhir dan
  tandai `threshold_stale = true`.
- Nilai di luar `[h_min, h_max]` → clamp + alarm, jangan pernah menulis ambang
  negatif atau nol.

---

## 7. C6 — Action mapper (SRLG-aware)

**Tanggung jawab.** Menerjemahkan himpunan status jalur menjadi bobot target.

**Proses.** Fungsi murni `w_target = g(status[], config)`:

```
total = Σ w_nominal[l]
beban = 0
w_target = w_nominal (salinan)

# 1. Kumpulkan porsi jalur DIEVAKUASI
untuk setiap l dengan status DIEVAKUASI:
    beban += w_target[l]; w_target[l] = 0

# 2. Bagikan ke tujuan yang bukan satu SRLG
untuk setiap l DIEVAKUASI:
    kandidat = jalur SEHAT dengan SRLG berbeda dari l
    jika kandidat kosong: kandidat = jalur SEHAT mana pun
    bagi porsi proporsional w_nominal kandidat

# 3. Jika tidak ada jalur SEHAT sama sekali
jika semua DIEVAKUASI: kembalikan w_nominal
```

**Keluaran.** `w_target` (jumlah = `total`), plus daftar `redirects` untuk audit.

**Mode gagal.**
- Konfigurasi SRLG tidak lengkap → **tolak** (fail closed ke peta lama), karena
  rute evakuasi bisa salah.
- `TIDAK_DIKETAHUI` diperlakukan sebagai SEHAT untuk peta aksi, tetapi dicatat
  `provisional = true` (lihat ADR-08).

---

## 8. C7 — Quantizer (minimal remap)

**Tanggung jawab.** Mengubah bobot kontinu menjadi `N` bucket dan memilih
pemetaan dengan perubahan minimal.

**Proses.**

1. Hitung target bucket: `n_l = round(w_target_l × N)`, koreksi agar `Σ n_l = N`
   (metode sisa terbesar).
2. Definisikan matriks keuntungan: `gain[l][b] = 1` jika bucket `b` saat ini
   milik `l` dan `n_l` masih kurang, `0` jika tidak.
3. Pertahankan sebanyak mungkin bucket pada jalur asalnya; pindahkan hanya bucket
   yang diperlukan. `remap_count = N − Σ_l min(c_l, n_l)` dengan `c_l` = jumlah
   bucket lama jalur `l`.
4. Hasilkan `bucket_map` baru dan `remap_count`, `bucket_delta` (daftar bucket
   yang berpindah).

**Keluaran.** `bucket_map` (array `N` berisi `link_id`), `remap_count`,
`bucket_delta`.

**Mode gagal.**
- `N` berubah → larang saat runtime; hanya boleh saat jadwal pemeliharaan.
- `bucket_map` lama hilang → bangun ulang dari router (baca routing-mark) sebelum
  menghitung; jika gagal, mulai dari nominal dan catat `cold_start = true`.

> **Mengapa menghitung remap, bukan menulis ulang semua bucket?** Menulis ulang
> semua bucket meningkatkan F dan memindahkan koneksi baru yang sebenarnya tidak
> perlu. Invarian 3 di `00_PETA_ARSITEKTUR.md` menegaskan ini.

---

## 9. C8 — Safety supervisor

**Tanggung jawab.** Gerbang terakhir sebelum tulis. Menolak aksi yang melanggar
invarian atau berada di luar batas operasional.

**Pemeriksaan (semua harus lulus).**

| # | Pemeriksaan | Aksi bila gagal |
|---|---|---|
| S1 | `Σ bucket = N`, semua `link_id` valid | tolak, alarm `INVALID_MAP` |
| S2 | setiap jalur DIEVAKUASI punya tujuan evakuasi yang SRLG-berbeda (kecuali semua dievakuasi) | tolak |
| S3 | `remap_count ≤ remap_max` per siklus | tunda atau pecah menjadi beberapa siklus |
| S4 | `write_rate` ≤ batas per menit/jam | tunda, alarm `WRITE_STORM` |
| S5 | mode `shadow` tidak pernah menulis | paksa no-op |
| S6 | perubahan konfigurasi belum disetujui operator (saat produksi) | tolak sampai disetujui |
| S7 | kontroler dalam status `DEGRADED` (galat API berulang) | tulis hanya nominal/rollback |

**State.** Penghitung galat berurutan, timestamp tulis terakhir, jumlah tulis per
jendela, flag `frozen` (operator menekan *pause*).

---

## 10. C9 — Actuator adapter

**Tanggung jawab.** Satu-satunya komponen yang memegang kredensial tulis dan
mengeksekusi perubahan pada perangkat.

**Proses.**

```
diff = bandingkan(bucket_map_lama, bucket_map_baru)
if diff kosong: return NO_CHANGE
if mode == shadow: catat(diff); return SHADOW_LOGGED
kirim tulis (batch per routing-mark / nftables set)
baca balik konfigurasi → verifikasi == bucket_map_baru
catat result, latency_ms, http_status
```

**Adapter yang didukung.**

| Adapter | Target | Mekanisme |
|---|---|---|
| `routeros_rest` | MikroTik | HTTPS `/rest/ip/firewall/mangle` + `/ip/route` |
| `nftables` | Linux mini-PC | `nft` set + `ip route` / `ip rule` |
| `null` | replay/simulasi | tidak menulis; hanya mencatat |

**Mode gagal.**
- HTTP 4xx (kesalahan konfigurasi) → jangan ulangi; alarm + kembalikan peta lama.
- HTTP 5xx / timeout → ulangi dengan backoff terbatas (mis. 3×); jika gagal,
  `rollback_to_last_known_good()`.
- Baca-balik tidak cocok → anggap gagal; rollback; alarm `VERIFY_MISMATCH`.

---

## 11. C10 — Store

**Tanggung jawab.** Menyimpan state dan riwayat agar keputusan dapat diulang dan
metrik dapat dihitung.

**Tabel inti** (detail di `05_MODEL_DATA_DAN_SKEMA.md`): `probe_sample`,
`cusum_state`, `threshold_history`, `bucket_map_history`, `decision_log`,
`connection_stats`, `metrics_hourly`, `incident`, `config_version`.

**Properti.** SQLite mode WAL, satu penulis (thread loop cepat), pembaca
dashboard boleh bersamaan. Retensi diatur per tabel.

**Mode gagal.**
- Disk penuh → hentikan tulis router (tidak boleh mengambil keputusan tanpa
  jejak), alarm `STORE_FULL`.
- File korup → pulihkan dari backup harian; jika tidak ada, mulai
  `TIDAK_DIKETAHUI` dan peta nominal.

---

## 12. C11 — Slow-loop estimator

**Tanggung jawab.** Mengestimasi parameter biaya dari data nyata, bukan asumsi.

| Parameter | Cara estimasi (contoh) | Jendela |
|---|---|---|
| `λ` laju koneksi baru | jumlah koneksi baru / detik dari snapshot tabel koneksi | 1–5 menit |
| `L` umur median | median `timeout`/umur koneksi aktif | 5–15 menit |
| `G` sisa degradasi | durasi degradasi historis − waktu sejak mulai | per kejadian |
| `H` headroom | `(kapasitas − utilisasi) / kapasitas` per jalur sehat | 1–5 menit |
| `β(H)` | fungsi turun saat `H` naik | mengikuti `H` |
| `ν` laju perubahan | jumlah transisi nyata / jam (dari label/insiden) | 1 jam |

**Keluaran.** Baris `connection_stats` + `threshold_history` baru.

**Mode gagal.**
- Tabel koneksi tidak dapat dibaca → pertahankan estimasi terakhir, tandai
  `stale`, jangan ubah ambang.
- Outlier (mis. `λ` melonjak karena serangan) → gunakan median bergulir, bukan
  nilai sesaat.

---

## 13. C12 — Audit & metrics

**Tanggung jawab.** Menghitung E, U, F, tunda, dan alarm palsu dari data
tersimpan, serta memisahkan data per skenario (A–E).

**Definisi operasional.**

| Metrik | Rumus dari data |
|---|---|
| `E` | koneksi baru yang jatuh pada jalur berstatus DIEVAKUASI / total koneksi baru |
| `U` | `1 − utilisasi/ kapasitas` pada jalur SEHAT, dirata-rata berbobot |
| `F` | jumlah baris `decision_log` dengan `write = true` per jam |
| tunda evakuasi | `decision_log.t_monitor − incident.t_true_degradasi` |
| tunda pemulihan | `decision_log.t_monitor − incident.t_true_pulih` |
| alarm palsu | transisi tanpa insiden terkait dalam jendela `W` |

**Mode gagal.**
- Insiden tidak berlabel → metrik tunda tidak dihitung (bukan diisi nol),
  dilaporkan sebagai cakupan data.

---

## 14. C13 — Ops API & dashboard

**Tanggung jawab.** Memberi operator pandangan dan kendali minimal.

**Fitur minimum.** Status tiap jalur (`SEHAT/DIEVAKUASI/TIDAK_DIKETAHUI`),
`S↓/S↑` terkini, ambang aktif + versi, peta bucket + riwayat, mode
(`shadow/active/paused`), tombol **Pause**, **Rollback ke nominal**, ekspor CSV,
health kontroler, dan daftar alarm.

**Batas.** Tidak ada endpoint yang menerima perintah tulis langsung ke router;
rollback dilakukan dengan mengubah state di kontroler, lalu actuator menulis.

---

## 15. C14 — Config manager

**Tanggung jawab.** Memuat, memvalidasi, dan memberi versi konfigurasi.

**Validasi wajib.** Total bobot nominal = 1, `N` konsisten, setiap jalur punya
SRLG, tabel LLR mencakup semua `2^M` pola, `h_min < h_max`, target probe tidak
kosong, dan kredensial tidak ditulis di file yang masuk repo.

**Mode gagal.**
- Konfigurasi tidak valid → **jangan start loop cepat** (fail closed), tampilkan
  daftar galat.
- Perubahan konfigurasi di produksi → butuh flag persetujuan operator (dicek S6).

---

## Cek pemahaman

1. Komponen mana yang fungsi murni (tanpa state), dan mengapa itu berguna?
2. Mengapa `S↑` memakai `llr_up` yang berbeda dari `llr` degradasi?
3. Apa yang dilakukan safety supervisor jika `remap_count` melebihi batas?
4. Mengapa actuator melakukan baca-balik setelah menulis?
5. Mengapa store penuh harus menghentikan penulisan ke router?
6. Mengapa config manager menolak start bila SRLG tidak lengkap?
