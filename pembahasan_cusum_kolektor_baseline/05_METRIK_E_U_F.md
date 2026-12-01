# 05. Metrik — Dari Deret Status ke E, U, F, Tunda, Alarm Palsu

> **Subbab proposal:** 1.5 (tujuan: metrik E/U/F), 2.7.1 (operasional variabel
> terikat), rekomendasi telaah **R1** (definisi formal E/U/F) dan **R2**
> (frontier E–U)

## 1. Definisi operasional persis seperti yang dijalankan mesin

Notasi per jalur `i`: `n_i` = jumlah siklus, `w_i` = bobot (pangsa byte WAN,
ternormalisasi), `link_bad` = `b ≥ 1` (02 §4), status ∈ {SEHAT, DIEVAKUASI}.

| Metrik | Rumus implementasi | Makna |
|---|---|---|
| **E** paparan | `Σ wᵢ·#[buruk ∧ SEHAT] / Σ wᵢ·nᵢ` | fraksi beban tetap dikirim ke jalur yang sedang buruk |
| **U** kapasitas tertahan | `Σ wᵢ·#[tidak buruk ∧ DIEVAKUASI] / Σ wᵢ·nᵢ` | fraksi kapasitas sehat yang sengaja ditahan (biaya keputusan konservatif) |
| **F** frekuensi rekonfigurasi | `jumlah transisi / jam` | seringnya peta berubah (stabilitas keputusan) |
| **Tunda deteksi** | `(indeks transisi masuk − awal episode) × Δt`, rata-rata atas episode yang terdeteksi | secepat mana keputusan mengikuti kenyataan |
| **Alarm palsu** | transisi masuk DIEVAKUASI yang **tidak** berada dalam episode mana pun | keputusan yang tidak punya alasan |
| **Episode** (operasional, tanpa label) | run `link_bad` ≥ `--ep-min 3` siklus (≥18 detik) | proxy ground truth dari data tanpa label |

Semua kebijakan dihitung dari **siklus yang identik** (replay) — perbedaan
murni dari aturan keputusan.

## 2. Hasil agregat — run kanonik (19,89 jam · 35.165 siklus · 3 jalur)

| Kebijakan | E | U | F/jam | Transisi | Alarm palsu | Tunda | Episode terdeteksi |
|---|---:|---:|---:|---:|---:|---:|---:|
| A — PCC statis | 0,01709 | 0 | 0 | 0 | 0 | — | 0 / 43 |
| B — k-sampel (k=3) | 0,01247 | 0,00238 | **2,11** | 42 | **0** | 12,0 s | 42 / 43 |
| C — CUSUM simetris | 0,01247 | 0,00690 | 1,56 | 31 | 6 | 10,8 s | 25 / 43 |
| **D — CUSUM asimetris** | **0,01189** | 0,02874 | **1,56** | 31 | 6 | 10,8 s | 25 / 43 |

Bobot jalur: ether1 0,3216 · ether2 0,3004 · ether3 0,378 (dari delta byte
`rx+tx` selama rekaman; counter reset/reboot otomatis dibuang).

## 3. Baca hasilnya

1. **D menang pada E pada F setara** — D dan C sama-sama 1,56 transisi/jam,
   tetapi E D lebih rendah (0,01189 vs 0,01247): pemulihan yang sabar tidak
   menambah frekuensi rekonfigurasi, hanya menunda pemulihan semu.
2. **U adalah harga keputusan itu** — U_D (0,0287) ≈ 4× U_C (0,0069): D
   menahan kapasitas sehat lebih lama. Inilah titik pada **frontier E–U**
   (R2): klaim yang benar bukan "E lebih rendah pada U setara" semata, tetapi
   membandingkan beberapa titik ambang (matched-U / luas area frontier).
3. **B paling jujur tetapi paling gelisah** — 0 alarm palsu (semua evakuasi
   punya episode), tapi F 2,11/jam (35% lebih sering menulis) dan tunda
   terbesar (12,0 s): hitungan tetap tidak menimbang kuat bukti.
4. **A adalah pagar atas** — E 0,01709 tanpa biaya apa pun; semua kebijakan
   adaptif harus mengalahkannya agar layak (semua lolos).

## 4. Metrik per jalur (JSON ringkasan → `antarmuka.<iface>.metrik`)

**ether1-ISP-A** — 11.719 siklus · 22 episode · h↓ 16,5 / h↑ 66:

| Kebijakan | E_raw | U_raw | Transisi | Alarm | Tunda |
|---|---:|---:|---:|---:|---:|
| A | 245 | 0 | 0 | 0 | — |
| B | 215 | 46 | 22 | 0 | 12,0 s |
| C | 230 | 119 | 8 | 0 | 14,2 s |
| D | 221 | **458** | 8 | 0 | 14,2 s |

**ether2-ISP-B** — 11.718 siklus · 18 episode · h↓ 10 / h↑ 40:

| Kebijakan | E_raw | U_raw | Transisi | Alarm | Tunda |
|---|---:|---:|---:|---:|---:|
| A | 246 | 0 | 0 | 0 | — |
| B | 215 | 36 | 17 | 0 | 12,0 s |
| C | 204 | 142 | 19 | 5 | 9,4 s |
| D | 191 | **616** | 19 | 5 | 9,4 s |

**ether3-ISP-C** — 11.728 siklus · 3 episode · h↓ 6 / h↑ 24 (jalur bersih):

| Kebijakan | E_raw | U_raw | Transisi | Alarm | Tunda |
|---|---:|---:|---:|---:|---:|
| A | 126 | 0 | 0 | 0 | — |
| B | 33 | 6 | 3 | 0 | 12,0 s |
| C | 29 | 0 | 4 | 1 | 8,0 s |
| D | 29 | 12 | 4 | 1 | 8,0 s |

Pola konsisten: **D ≤ C pada E** di ketiga jalur, **U_D ≫ U_C** di ketiga
jalur, F identik (D dan C memakai h↓ sama; yang berbeda hanya h↑).

## 5. Batasan definisi (wajib dibaca sebelum mengutip angka)

| Definisi | Batasan | Pengaruh |
|---|---|---|
| `link_bad` | operasional (b ≥ 1), tanpa label insiden nyata | E bisa sedikit overcount bila satu target spike sebentar |
| Episode `ep_min = 3` | tanpa label hujan/obstruksi | tunda & alarm = **pendekatan**, bukan kebenaran absolut |
| Bobot `w` konstan per file | bukan headroom hidup H(t) | U belum menangkap "kapasitas langka" — proposal menghitung U dari utilisasi per siklus (butuh counter per interval) |
| Tunda hanya untuk episode terdeteksi | episode tak terdeteksi dihitung terpisah (`episode_terdeteksi`) | rata-rata tunda tidak boleh dibaca tanpa angka deteksi |
| F = tulis (transisi status) | pemetaan bucket bisa tidak berubah walau status berubah | F di sini **batas atas** frekuensi tulis riil |

## Cek pemahaman

1. Mengapa F kebijakan D sama dengan C, padahal h↑ berbeda empat kali lipat?
2. Apa arti U_D ≈ 4× U_C — apakah berarti D "borong" kapasitas?
3. Rumus E mana yang akan berubah bila headroom H(t) dihitung per siklus?