# 08. Pemetaan ke Proposal

> Matriks ketertelusuran: setiap klaim, subbab, persamaan `(1)`–`(10)`, dan
> hipotesis (`H1`, `H2`) pada `proposal_baru.docx` dipetakan ke **file
> arsitektur**, **komponen (C1–C14)**, **diagram**, dan **cara membuktikannya**.

---

## 1. Subbab proposal → file arsitektur

| Subbab proposal | Judul / Isi utama | File arsitektur | Komponen | Diagram |
|---|---|---|---|---|
| 1.3–1.7 | Rumusan masalah, Hipotesis (`H1`, `H2`), Tujuan (1 umum + 3 khusus), Manfaat, Batasan (7 butir) | `01` §1, §4–5; `08` §5 | C1–C14 | `diagram/c4_konteks.mmd` |
| 2.3 (2.3.1–2.3.6) | Tahapan NDLC (*Analysis* s.d. *Management*) | `07` §3, `10` §1–3 | — | `07` §3 |
| 2.4 (Tabel 2–3) | Perangkat keras (RB1100AHx4, `ether1–3`, Server Controller) & lunak (RouterOS API-SSL `librouteros`, JSONL, `nftables`, `tc/netem`) | `02` §2–3, `06` §1–3 | C2, C9, C10 | `diagram/deployment.mmd` |
| 2.5.1 (Gambar 8) | Arsitektur sistem (kontroler eksternal via API-SSL, `/ping` per WAN) | `00` §1–3, `02` §1 | C1–C14 | `diagram/c4_konteks.mmd`, `diagram/c4_container.mmd` |
| 2.5.2 (Gambar 9, Tabel 4) | Perancangan basis data metrik (berkas JSONL primer) | `05` §1–5 | C10, C12 | — |
| 2.5.3 (Pers. 1–5, Tabel 5–6) | Model observasi (`W = 900 s`, `+30 ms`), LLR dua nilai (+ varian Bernoulli), CUSUM dua arah (reset `S↓` & `S↑`), tunda Lorden | `03` §3–5, `04` §1–3 | C2, C3, C4 | `diagram/alur_cepat.mmd`, `diagram/state_jalur.mmd` |
| 2.5.4 (Pers. 6–9, Gambar 10) | Penentuan ambang adaptif berbasis kondisi operasional (`H(t)`, `β(H)`, `h↓*`, `h↑*`, satuan koneksi-detik & kapasitas-detik) | `03` §6, §12; `04` §4 | C5, C11 | `diagram/06_dua_loop.png` |
| 2.5.5 (Pers. 10) | Peta aksi sadar SRLG & keputusan rasio PCC (kuantisasi hash minimal-remap, ubah `new-routing-mark`) | `02` §4–5, §7; `03` §7–8, §10 | C6, C7, C9 | `diagram/alur_cepat.mmd` |
| 2.5.6 (Gambar 11) | Diagram alur sistem keseluruhan (loop cepat `Δt ≈ 6 s` + loop lambat `120 s` dengan Hukum Little `L = K/λ`, `q_0` tidak diperbarui di loop lambat) | `00` §4–5, `04` §1, §4 | C1–C11 | `diagram/06_dua_loop.png`, `diagram/alur_cepat.mmd` |
| 2.6.1–2.6.2 (Tabel 7–8) | Variabel penelitian & skenario lapangan (`A`–`E`, replay, bayangan, blok waktu seimbang `A` vs `D`) | `04` §7–8, `07` §3, `08` §4 | C4, C5, C12 | — |
| 2.6.3 | Skenario pengujian terkendali (pelengkap: `tc/netem`, antrean pembatas *headroom*, PCC vs `nftables`) | `02` §6, `06` §6 | C9, C12 | `diagram/deployment.mmd` |
| 2.6.4 | Prosedur pengambilan data & pelabelan *ground truth* 60 s | `05` §6, `07` §6 | C2, C10, C12 | — |
| 2.7.1–2.7.3 (Tabel 9) | Analisis deskriptif, uji normalitas Shapiro–Wilk, uji hipotesis `H1` & `H2` (berpasangan / Mann–Whitney U, ukuran efek, bootstrap 95%) | `01` §5, `05` §4, §6; `08` §5 | C12 | — |
| 2.7.4 | Analisis frekuensi perubahan status (`F` replay vs aktif dipisah antara transisi status & remap loop lambat) | `03` §13, `05` §6 | C4, C7, C12 | `diagram/state_jalur.mmd` |
| 2.7.5 | Analisis stratifikasi berdasarkan kondisi lingkungan (cuaca, jam sibuk, *headroom*) | `05` §4 (`metrics_hourly`), `07` §3 | C11, C12 | — |

---

## 2. Konsep proposal → mekanisme arsitektur

![Alur algoritma](diagram/alur_algoritma.png)

| Konsep | Dinyatakan di proposal | Diwujudkan sebagai |
|---|---|---|
| Kontroler eksternal | kontroler di luar *data plane* router via RouterOS API-SSL | server Ubuntu 22.04, L2–L5 (`00` §3, `06` §2–3) |
| Independen terhadap merek perangkat | logika keputusan tidak terikat satu merek router | `Actuator adapter` terpisah: `routeros_apissl`, `nftables`, `null` (`03` §10) |
| Probe multi-target via router | `/ping` `M = 2` target (`1.1.1.1`, `8.8.8.8`) per antarmuka WAN | C2 memanggil API-SSL `/ping count=1 interface=<wan>` (`06` §2.1) |
| Pola observasi & LLR | `y ∈ {00, 10, 01, 11}`, Pers. (1)–(3), Tabel 5–6 | C3 dengan tabel LLR kalibrasi 19 sesi (+ varian Bernoulli) (`03` §4) |
| CUSUM dua arah | `S↓/S↑` (Pers. 4), reset keduanya saat transisi | C4 + state machine (`03` §5, `04` §3) |
| Ambang adaptif operasional | `h↓*/h↑*` dari fungsi objektif & `H(t)` (Pers. 6–9) | C5 + C11 (Hukum Little `L = K/λ`) + record `threshold_update` (`03` §6, §12) |
| Peta aksi sadar SRLG | evakuasi Starlink → FO (`G_LEO` terpisah dari `G_FO`) | C6 + definisi SRLG eksplisit (`02` §4, `03` §7) |
| Kuantisasi minimal-remap | `Q_N` memilih pemetaan perubahan minimum (Pers. 10) | C7 (Hamilton largest-remainder + minimal remap) (`03` §8) |
| Komitmen per-koneksi | koneksi lama tetap pada jalurnya (NAT/conntrack) | ubah `new-routing-mark` hanya bagi koneksi baru (`02` §7, `07` §4) |
| Event-driven write | penulisan ke router hanya saat `bucket_map` berubah | C8/C9 + audit `decision_log.write` (`00` §6) |
| Mode bayangan & replay | hitung serentak `A`–`E` tanpa menyentuh pelanggan | akun `ctrl-ro`, `shadow: true`, adapter `null` (`04` §7–8, `07` §3) |
| Rollback seketika | kembalikan rasio nominal tanpa memutus sesi aktif | `POST /control/rollback` lewat C8 → C9 (`06` §4.4, `07` §4) |

---

## 3. Metrik → sumber data → cara verifikasi

| Metrik | Definisi operasional yang tepat (Tabel 7 & Subbab 2.6.4) | Sumber data | Verifikasi |
|---|---|---|---|
| **`E` (paparan)** | Porsi koneksi baru (atau siklus probe pada replay sebagai padanannya) yang dikirim ke **jalur yang teridentifikasi terdegradasi menurut *ground truth* jendela 60 detik berikutnya** | `probe` (*ground truth* 60 s) + `bucket_map` / `laju_baru` (`λ_i`) | verifikasi silang manual pada sampel 1 jam episode degradasi |
| **`U` (kapasitas tertahan)** | Porsi kapasitas **jalur yang sebenarnya SEHAT** (menurut *ground truth*) namun **sedang dievakuasi/ditahan** oleh kebijakan | `probe` (*ground truth* 60 s) + `cusum_sample.status` + `capacity_mbps` | pastikan berbeda dari *headroom* `H`; cek pada rekaman bersih (Tabel 11) |
| **`F` (frekuensi rekonfigurasi)** | Jumlah perubahan pemetaan per jam; replay = transisi status/jam, fase aktif memisahkan transisi status & remap loop lambat (Subbab 2.7.4) | `decision_log` (`trigger_kind`: `STATUS_TRANSITION` vs `SLOW_LOOP_WEIGHT`) | jumlah baris `write = true` = jumlah panggilan `/mangle/set` sukses |
| **Tunda evakuasi** | Selisih waktu keputusan evakuasi terhadap awal episode degradasi berlabel | `incident` ⨝ `decision_log` | tinjau manual ≥ 10 episode degradasi nyata & uji terkendali |
| **Tunda pemulihan** | Selisih waktu keputusan pulih terhadap akhir episode degradasi berlabel | `incident` ⨝ `decision_log` | idem |
| **Alarm palsu** | Evakuasi yang terjadi tanpa episode degradasi nyata (/jam) | `decision_log` vs *ground truth* bersih | bandingkan dengan laju empiris Tabel 11 (`0,33–0,34/jam` LEO, `0,00/jam` FO) |
| **QoS sisi klien** | Delay, jitter, packet loss, throughput klien uji (`PC1`) | pengukuran `ping`, `iperf3`, `speedtest-cli` pada segmen SW2 | pengukuran pada blok waktu seimbang (`A` vs `D`) |

---

## 4. Skenario A–E → konfigurasi arsitektur (Tabel 8 proposal)

| Skenario | Peran | Realisasi pada kontroler | Aktuator |
|---|---|---|---|
| **A** Baseline | pembanding produksi | PCC statis rasio tetap `1:1:1` (eksisting lokasi penelitian), tanpa penyesuaian otomatis | router produksi (blok seimbang vs D) & replay |
| **B** Histeresis `k`-sampel-berturut | pembanding | ganti modul C4 dengan aturan `k` sampel berturut-turut (acuan `k = 3`; variasi asimetris `k↑ = m·k↓` untuk sapuan kurva `E–U`) | replay & mode bayangan (counterfactual) |
| **C** CUSUM simetris | pembanding | C4 CUSUM dua arah dengan `h↑ = h↓` dan peta aksi SRLG sama dengan D | replay & mode bayangan (counterfactual) |
| **D** Usulan | kandidat utama | penuh: CUSUM dua arah + ambang adaptif berbasis kondisi operasional (`h↓*, h↑*`) + peta aksi SRLG + kuantisasi minimal-remap | replay, bayangan, uji terkendali (`routeros_apissl` & `nftables`), serta aktif produksi (blok seimbang vs A) |
| **E** Acuan batas | referensi batas bawah `E` | FO sebagai jalur utama dengan failover ke Starlink (bukan kandidat operasional) | replay & mode bayangan |

**Konsekuensi arsitektur (ADR-11):** C4 dan C5 dipisah sebagai modul kebijakan
yang dapat dipertukarkan (`decide(state, sample, params) -> transition?`) tanpa
mengubah C6–C9.

---

## 5. Hipotesis penelitian → bukti arsitektur (Subbab 1.4 & Tabel 9)

Sesuai revisi final Subbab 1.4 `proposal_baru.docx`, penelitian menguji **dua
hipotesis kerja (`H1` dan `H2`)**:

| Hipotesis | Rumusan final di proposal | Perbandingan & uji statistik (Tabel 9) | Sumber bukti arsitektur |
|---|---|---|---|
| **H1** | *"Ambang adaptif berbasis kondisi operasional menurunkan paparan koneksi pada jalur terdegradasi (E) dan frekuensi rekonfigurasi (F) dibandingkan histeresis k-sampel-berturut dan CUSUM simetris pada kapasitas tertahan (U) yang setara."* | `E` dan `F` per jam: **D vs B** dan **D vs C** pada kurva `E–U` (sapuan parameter ambang); **uji-t berpasangan** (normal) atau **Wilcoxon signed-rank** (tidak normal), `α = 0,05`, disertai ukuran efek & CI bootstrap 95% | `metrics_hourly` (replay 19 sesi & mode bayangan serentak), `05` §6 |
| **H2** | *"Sistem yang diusulkan menurunkan paparan E serta memperbaiki QoS sisi klien dibandingkan PCC statis saat terjadi degradasi jalur."* | `E` dan QoS klien per jam (`delay`, `jitter`, `packet loss`, `throughput`; dengan `U` dilaporkan sebagai pembanding kapasitas): **D vs A**; uji berpasangan (replay/bayangan) atau **Mann–Whitney U** (fase produksi blok waktu seimbang) | `metrics_hourly` + pengukuran klien uji `PC1` (segmen SW2) + `incident` |

Setiap klaim pengujian wajib mencantumkan `scenario`, `config_version`, dan
rentang waktu sesi JSONL agar 100% dapat direproduksi.

---

## 6. Status bukti klaim arsitektur (jujur & terukur)

| # | Klaim / Parameter | Status saat ini | Cara menutup / memverifikasi |
|---|---|---|---|
| K1 | p95 latensi pemrosesan L3 ≤ 250 ms (≤ 800 ms dengan tulis API-SSL) | target desain | ukur `decision_log.latency_ms` pada replay & fase aktif |
| K2 | Kalibrasi `β_0` dan `ε_H` menstabilkan pergerakan `h↑/h↓` saat *headroom* menipis | perlu kalibrasi tahap *Simulation Prototyping* | sapuan parameter pada replay 19 sesi (~106 jam) & uji antrean pembatas |
| K3 | Margin `bad_rtt_margin_ms = 30 ms` dan `p_1 = 0,25` sesuai seluruh rezim cuaca/beban | kalibrasi awal (Tabel 5–6) | kalibrasi ulang dan analisis sensitivitas pada tahap *Simulation Prototyping* |
| K4 | Degradasi dua Starlink berkorelasi kuat (dasar satu grup SRLG `G_LEO`) | **sudah terkonfirmasi di studi pendahuluan** (`0,57–0,78`, gabungan `0,64`, `86×` peluang dasar) | lanjutkan verifikasi stratifikasi cuaca (hujan vs cerah) pada fase utama (Subbab 2.7.5) |
| K5 | Replay offline 100% deterministik pada semua skenario `A`–`E` | desain | uji regresi replay berulang pada berkas JSONL identik |
| K6 | Perilaku identik pada PCC RouterOS dan Linux `nftables` (`jhash`) | desain | uji terkendali berulang (`tc/netem`, Subbab 2.6.3) |

---

## 7. Peta kebaruan (*novelty*) pada arsitektur

| Kebaruan | Titik arsitektur | Bukti pembeda terukur |
|---|---|---|
| Ambang adaptif berbasis kondisi operasional (menyatukan CUSUM dua arah, komitmen per-koneksi, dan *headroom*) | C5 + C11 (`H(t)`, `β(H)`, Hukum Little `L = K/λ`, Pers. 6–9) | `h↑/h↓` menyempit otomatis saat `H` menipis, tercatat berversi di `threshold_update` |
| Peta aksi sadar SRLG | C6 + konfigurasi SRLG (`02` §4) | evakuasi `SL-A`/`SL-B` diarahkan ke `FO`, tidak menumpuk ke Starlink lain |
| Kuantisasi hash perubahan minimal berbasis kejadian | C7 + C8 + C9 (Pers. 10) | `remap_count` minimum, `write = 0` saat tanpa transisi, koneksi aktif tetap aman |

---

## 8. Cek konsistensi antar-file

- [x] Semua komponen C1–C14 konsisten di `00` §7, `03`, `peta_komponen.csv`, dan `diagram/c4_container.mmd`.
- [x] Semua invarian di `00` §6 memiliki pemeriksaan pada C8 (`03` §9).
- [x] Protokol RouterOS API-SSL (`port 8729`, `librouteros`) & `/ping` per antarmuka WAN konsisten di `00`–`10` dan seluruh diagram.
- [x] Penyimpanan primer JSONL (format `collector.py` & Tabel 4) konsisten di `00`, `03`, `05`, `06`, `07`, `09` (ADR-07), `10`, dan diagram.
- [x] Definisi `E`, `U`, `F` dan hipotesis `H1`, `H2` (tanpa `H0`) konsisten dengan `proposal_baru.docx`.

---

## Cek pemahaman

1. Mengapa C4 dan C5 harus dapat diganti kebijakannya tanpa mengubah C6–C9?
2. Mengapa definisi `U` pada Subbab 2.6.4 membutuhkan *ground truth* jalur sehat,
   bukan sekadar membaca utilisasi antarmuka router?
3. Bagaimana cara menguji klaim inti bahwa asimetri ambang mengecil ketika
   *headroom* menipis pada analisis Bab II?
4. Mengapa status K4 berbeda dari K1–K3?
