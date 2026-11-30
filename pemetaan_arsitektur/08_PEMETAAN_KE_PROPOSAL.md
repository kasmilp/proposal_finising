# 08. Pemetaan ke Proposal

> Matriks ketertelusuran: setiap klaim arsitektur di proposal harus punya
> **lokasi di folder ini**, **komponen**, **diagram**, dan **cara membuktikannya**.
> Jika ada baris tanpa pembuktian, itu adalah celah yang harus ditutup sebelum
> sidang.

---

## 1. Subbab proposal → file arsitektur

| Subbab proposal | Isi | File arsitektur | Komponen | Diagram |
|---|---|---|---|---|
| 2.3 | Tahapan NDLC | `07` §3 | — | `07` §3 |
| 2.4 | Perangkat keras & lunak | `02` §2–3 | — | `diagram/deployment.mmd` |
| 2.5.1 | Arsitektur sistem | `00` §1–3, `02` §1 | C1–C13 | `diagram/c4_konteks.mmd`, `diagram/c4_container.mmd` |
| 2.5.2 | Basis data metrik | `05` §2–5 | C10, C12 | — |
| 2.5.3 | Model observasi & LLR | `03` §4 | C3 | `diagram/alur_cepat.mmd` |
| 2.5.4 | Ambang asimetris | `03` §6, `04` §3 | C5 | `diagram/state_jalur.mmd` |
| 2.5.5 | Peta aksi SRLG | `02` §4, `03` §7 | C6 | `diagram/c4_konteks.mmd` |
| 2.5.6 | Kuantisasi hash & alur | `03` §8, `04` §1 | C7 | `diagram/alur_cepat.mmd` |
| 2.6.3 | Prosedur pengambilan data | `05` §2, `07` §6 | C2, C10, C12 | — |
| 2.7.1 | Analisis deskriptif & kurva E–U | `05` §5 | C12 | — |
| 2.7.3 | Uji hipotesis | `01` §5 | C12 | — |
| 2.7.4 | Analisis flapping | `04` §3, `05` §5 | C4, C12 | `diagram/state_jalur.mmd` |

---

## 2. Konsep proposal → mekanisme arsitektur

![Alur algoritma](diagram/alur_algoritma.png)

| Konsep | Dinyatakan di proposal sebagai | Diwujudkan sebagai |
|---|---|---|
| Kontroler eksternal | "kontroler di luar router" | server Linux, L2–L5 di `00` §3 |
| Netral-vendor | "model tidak terikat merek" | `Actuator adapter` dengan 3 implementasi (`03` §10) |
| Probe multi-target | "M target per jalur" | C2 + `diagram/alur_cepat.mmd` |
| Pola observasi | "00/10/01/11" | C3, tabel LLR (`03` §4) |
| CUSUM dua arah | "S↓/S↑" | C4 + state machine (`04` §3) |
| Ambang dari biaya | "h↓/h↑ = f(biaya, H)" | C5 + `threshold_history` (`05` §2) |
| Peta aksi SRLG | "Starlink → FO" | C6 + tabel SRLG (`02` §4) |
| Kuantisasi minimal-remap | "bucket 1/N, remap minimal" | C7 + `bucket_delta` (`05` §2) |
| Komitmen per-koneksi | "koneksi lama tidak terganggu" | invarian 1, 3 (`00` §6), `07` §4 |
| Event-driven write | "tulis hanya bila berubah" | C8/C9, `decision_log.write` |
| Shadow mode | "hitung tanpa tulis" | C8 S5 + mode di `06` §5 |
| Rollback | "kembali ke nominal" | C8/C9 + `07` §4 |

---

## 3. Metrik → sumber data → cara verifikasi

| Metrik | Definisi operasional | Sumber data | Verifikasi |
|---|---|---|---|
| **E** paparan | koneksi baru ke jalur DIEVAKUASI / total koneksi baru | `decision_log.statuses` + snapshot koneksi | bandingkan dengan hitung manual satu jam |
| **U** kapasitas tertahan | `1 − utilisasi/kapasitas` jalur SEHAT | `connection_stats` | cocokkan dengan grafik interface router |
| **F** frekuensi | tulis per jam | `decision_log.write=1` | jumlah baris = jumlah request sukses di log adapter |
| Tunda evakuasi | `t_decision − t_true` | `incident` ⨝ `decision_log` | tinjau 10 kejadian manual |
| Tunda pemulihan | idem untuk SEHAT | idem | idem |
| Alarm palsu | transisi tanpa insiden | `decision_log` − `incident` | audit sampel |
| QoS klien | delay/jitter/loss/throughput | pengukuran klien uji | iperf3/ping pada jendela sama |

---

## 4. Skenario A–E → konfigurasi arsitektur

| Skenario | Peran | Konfigurasi di file ini | Aktuator |
|---|---|---|---|
| **A** Baseline | pembanding | `scenario.name: A`, rasio statis 1:1:1, tanpa loop cepat | router produksi (statis) |
| **B** k-sampel | pembanding | ganti C4 dengan aturan `k` berturut-turut (`04` §3 catatan) | mode bayangan (counterfactual) |
| **C** CUSUM simetris | pembanding | C5 dengan `h↓ = h↑`, peta aksi sama | mode bayangan (counterfactual) |
| **D** Usulan | diuji | konfigurasi penuh (`06` §5) | produksi |
| **E** Acuan batas | bukan kandidat | FO utama + failover Starlink, tanpa CUSUM | mode bayangan (counterfactual) |

**Konsekuensi arsitektur:** C4 dan C5 harus **dapat diganti kebijakan** tanpa
mengubah C6–C9. Karena itu C4/C5 dipisah sebagai modul dengan antarmuka
`decide(state, sample, params) -> transition?`, dan `scenario.name` memilih
implementasinya.

---

## 5. Hipotesis → bukti arsitektur

| Hipotesis | Klaim | Bukti yang harus ada | Lokasi |
|---|---|---|---|
| **H1** | D menurunkan E dan F pada U setara vs B dan C | kurva E–U, tabel F per jam, uji berpasangan | `metrics_hourly`, `05` §5 |
| **H2** | D menurunkan E dan memperbaiki QoS vs A | E per jam + QoS klien | `metrics_hourly`, `incident` |
| **H0** | tidak ada perbedaan | hasil uji statistik | `05` §5 (coverage) |

Setiap klaim di laporan harus menyebut **skenario**, **config_version**, dan
**rentang jam** yang dipakai, agar dapat direproduksi.

---

## 6. Klaim arsitektur yang **belum** punya bukti

Daftar ini jujur: hal-hal yang secara arsitektur sudah dirancang tetapi belum
dibuktikan oleh proposal.

| # | Klaim | Status | Cara menutup |
|---|---|---|---|
| K1 | p95 latensi loop cepat ≤ 250 ms | target desain | ukur `latency_ms` di replay + produksi |
| K2 | `remap_max_per_cycle = 4` cukup untuk mencegah badai tulis | asumsi | analisis sensitivitas dari log |
| K3 | `bad_rtt_margin_ms = 30` sesuai data lapangan | contoh | kalibrasi dari distribusi RTT |
| K4 | korelasi dua Starlink cukup tinggi untuk satu SRLG | asumsi | hitung koefisien korelasi `bad` WAN2 vs WAN3 |
| K5 | replay deterministik pada semua mode | desain | uji regresi replay |
| K6 | `hold_time = 2Δt` cukup | contoh | uji flapping skenario B/C |

---

## 7. Di mana "kebaruan" terlihat di arsitektur

Tiga titik yang membedakan implementasi ini dari PCC/failover biasa, dan di mana
ia berada di kode/desain:

| Kebaruan | Titik arsitektur | Bukti pembeda |
|---|---|---|
| Ambang dari biaya | C5 + `threshold_history` | `h↑/h↓` berubah saat `H` berubah, tercatat berversi |
| Aksi sadar SRLG | C6 + tabel SRLG (`02` §4) | rute evakuasi Starlink → FO, bukan Starlink lain |
| Remap minimal | C7 + `remap_count`/`bucket_delta` | F rendah pada U setara |

---

## 8. Cek konsistensi antar-file

Sebelum menyerahkan, jalankan pemeriksaan ini:

- [ ] Setiap komponen C1–C14 muncul di `03` **dan** `00` §7.
- [ ] Setiap invarian di `00` §6 punya pemeriksaan di C8 (`03` §9).
- [ ] Setiap tabel di `05` §2 dipakai minimal satu rumus di `05` §5.
- [ ] Setiap endpoint di `06` §4 punya pemanggil di `03` (C13).
- [ ] Setiap subbab proposal di §1 punya file tujuan.
- [ ] Setiap target di `01` §5 punya cara verifikasi di §3 tabel metrik.

---

## Cek pemahaman

1. Mengapa C4/C5 harus dapat diganti kebijakan tanpa mengubah C6–C9?
2. Mengapa setiap klaim laporan harus menyebut `config_version`?
3. Klaim mana yang masih berupa target desain, dan bagaimana menutupnya?
4. Mengapa "kebaruan" dipetakan ke titik arsitektur, bukan ke narasi?
