# 00. Peta Lengkap Rumus Usulan & Kamus Simbol

> **Tujuan folder ini (`pembelajaran_proposal/bedah_rumus_usulan/`):**  
> Memahami **setiap rumus usulan** pada `proposal_baru.docx` (Subbab 2.5.3–2.5.6 & Subbab 2.7.1) secara **mendalam dari nol**, mulai dari arti intuisi, definisi setiap simbol, cara membaca lisan di forum sidang, hingga **contoh hitung manual langkah demi langkah menggunakan data mentah riil** dari jaringan RT/RW Net Desa Waeura.

---

## 1. Isi Folder & Urutan Belajar

| Berkas | Rumus yang Dibedah | Fokus Utama |
|---|---|---|
| `00_PETA_RUMUS_DAN_SIMBOL.md` | R1–R9 (ikhtisar) | Peta alur data → keputusan + kamus lengkap semua simbol & cara bacanya |
| `01_MODEL_OBSERVASI_DAN_LLR.md` | **R1, R2, R3** | Dari ping mentah (`rtt_ms`, `loss`) → bit buruk `b(k,g)` → pola `y_k` → `q₀`, `q₁` → `ℓ(y)` & varian `ℓ(b)` |
| `02_CUSUM_DUA_ARAH_DAN_KL.md` | **R4, R5** | Akumulasi `S↓` / `S↑`, lantai nol, reset ganda, divergensi KL `D↓`/`D↑`, tunda Lorden `τ`, & `ARL` |
| `03_AMBANG_ADAPTIF_HEADROOM.md` | **R6, R7 (INTI NOVELTY)** | Hukum Little `L = K/λ`, headroom `H(t)`, bobot `β(H)`, turunan orde-pertama `h*`, serta `h↓*(i)` & `h↑*(i)` |
| `04_PETA_AKSI_SRLG_DAN_MINIMAL_REMAP.md` | **R8** | 3 aturan peta aksi sadar-SRLG, kuantisasi `n_i = Q_N(w_i)`, optimasi `m(t)` minimal-remap (`N=3` & `N=6`) |
| `05_METRIK_EVALUASI_E_U_F.md` | **R9** | Rumus `E` (paparan), `U` (kapasitas tertahan), `F` (frekuensi rekonfigurasi/jam), episode, tunda, & frontier `E–U` |
| `06_BEDAH_SIMULASI_SLIDE12_STARLINK_A.md` | **R1–R8 (utuh)** | Bedah numerik lengkap simulasi Slide 12 (0 s → 24 s → 342 s): Loop Cepat, Loop Lambat, SRLG, koreksi `h↑`, & skrip Q&A |
| `data_mentah_sampel.csv` | Data riil | 30 siklus (60 baris ping nyata `1.1.1.1` & `8.8.8.8`) dari `ether1-ISP-A` tanggal 13 Nov 2026 |
| `simulasi_hitung_rumus.py` | Verifikasi | Skrip Python mandiri untuk menghitung ulang seluruh angka R1–R9 secara deterministik |

---

## 2. Alur Besar: Dari Satu Paket Ping sampai Perubahan Rasio PCC

```text
[DATA MENTAH ROUTER]  rtt_ms & packet_loss ke 1.1.1.1 dan 8.8.8.8 tiap Δt = 6 s
        │
        ▼  (R1: Aturan Sampel Buruk — Modul 01)
   b(k,1), b(k,2) ∈ {0, 1}   ──►  Pola y_k ∈ {00, 10, 01, 11}
        │
        ▼  (R2–R3: Distribusi q0/q1 & LLR — Modul 01)
   Bobot bukti ℓ(y_k)  (+3,63 jika 11;  −0,288 jika selain 11 pada Starlink A)
        │
        ▼  (R4–R5: CUSUM Dua Arah & KL — Modul 02 · LOOP CEPAT 6 detik)
   S↓(k) = max(0, S↓(k−1) + ℓ)   atau   S↑(k) = max(0, S↑(k−1) − ℓ)
        │
        ├── Bandingkan dengan ambang h↓*(i) dan h↑*(i) ◄──┐
        │                                                 │
        ▼  (Jika melewati ambang → TRANSISI STATUS)       │  (R6–R7: INTI NOVELTY — Modul 03)
   Status baru: SEHAT ↔ DIEVAKUASI (reset S↓=S↑=0)        │   LOOP LAMBAT (tiap 2 menit):
        │                                                 │   K, λ → L = K/λ
        ▼  (R8: Peta Aksi SRLG + Minimal-Remap — Modul 04)│   C_sehat, B(t) → H(t) → β(H)
   Bobot w → kuantisasi n_i → pemetaan bucket m(t)        │   → hitung ulang h↓*(i) & h↑*(i)
        │                                                 │
        ▼  (Tulis ke MikroTik PCC / Linux nftables HANYA jika m(t) berubah)
   Audit & Evaluasi Frontier: E, U, F, Tunda, Alarm Palsu (R9 — Modul 05)
```

---

## 3. Kamus Lengkap Seluruh Simbol (Siap Baca Lisan di Sidang)

### Kelompok A — Pengamatan & LLR (Subbab 2.5.3)

| Simbol | Cara Baca Lisan | Pengertian Singkat | Satuan / Rentang | Sumber Data |
|---|---|---|---|---|
| $k$ | "indeks siklus ke-$k$" | Nomor urut siklus pengamatan berurutan | integer ($1, 2, 3, \dots$) | Clock monotonik kontroler |
| $\Delta t$ | "delta-$t$" | Durasi satu siklus pengamatan | detik ($\approx 6\text{ s}$ di kolektor) | Konfigurasi scheduler |
| $M$ | "em" | Jumlah target ping per jalur WAN | integer ($M = 2$: `1.1.1.1` & `8.8.8.8`) | Konfigurasi probe |
| $g$ | "indeks target $g$" | Nomor target ping ($g = 1$ atau $g = 2$) | $\{1, 2\}$ | Konfigurasi probe |
| $\text{RTT}_{k,g}$ | "R-T-T target $g$ siklus $k$" | Waktu bolak-balik (*round-trip time*) paket ping | milidetik ($\text{ms}$) | `/ping` RouterOS |
| $\text{med}_W(\text{RTT}_g)$ | "median bergulir jendela $W$" | Median RTT target $g$ selama $W = 900\text{ s}$ terakhir ($\approx 150$ siklus) | milidetik ($\text{ms}$) | Riwayat probe |
| $\mathbf{1}\{\cdot\}$ | "fungsi indikator" | Bernilai $1$ jika kondisi di dalam kurung benar, $0$ jika salah | $\{0, 1\}$ | Definisi matematis |
| $b(k,g)$ | "bit buruk target $g$ siklus $k$" | Status buruk satu target ($1$ = hilang atau RTT lonjak $> 30\text{ ms}$) | $\{0, 1\}$ | Hasil R1 |
| $y_k$ | "pola pengamatan $y$ siklus $k$" | Pasangan dua bit $(b(k,1), b(k,2))$ | $\{00, 10, 01, 11\}$ | Hasil R2 |
| $q_0(y)$ | "$q$-nol dari pola $y$" | Peluang munculnya pola $y$ saat jalur **normal** | $[0, 1]$, $\sum q_0 = 1$ | Kalibrasi berlabel (Tabel 5) |
| $q_1(y)$ | "$q$-satu dari pola $y$" | Peluang munculnya pola $y$ saat jalur **terdegradasi** | $[0, 1]$, $\sum q_1 = 1$ | Model campuran R2 |
| $p_1$ | "$p$-satu" | Tambahan peluang kedua target buruk serentak (`11`) saat degradasi | $(0, 1)$ (model awal $0{,}25$) | Siklus berat empiris |
| $\ell(y)$ | "L-L-R dari pola $y$" | *Log-likelihood ratio* = kekuatan bukti degradasi dalam satu siklus | **nat** (logaritma natural) | Hasil R3 |

### Kelompok B — CUSUM Dua Arah & Divergensi (Subbab 2.5.3)

| Simbol | Cara Baca Lisan | Pengertian Singkat | Satuan / Rentang |
|---|---|---|---|
| $S_k^\downarrow$ | "$S$-turun pada siklus $k$" | Akumulasi bukti **degradasi** (aktif saat jalur `SEHAT`) | nat ($\ge 0$) |
| $S_k^\uparrow$ | "$S$-naik pada siklus $k$" | Akumulasi bukti **pemulihan** (aktif saat jalur `DIEVAKUASI`) | nat ($\ge 0$) |
| $h_\downarrow,\; h_\uparrow$ | "$h$-turun, $h$-naik" | Ambang evakuasi (`SEHAT→DIEVAKUASI`) & ambang pemulihan (`DIEVAKUASI→SEHAT`) | nat ($[h_{\min}, h_{\max}]$) |
| $D_\downarrow,\; D_\uparrow$ | "$D$-turun, $D$-naik" | Divergensi Kullback–Leibler $\mathrm{KL}(q_1 \parallel q_0)$ & $\mathrm{KL}(q_0 \parallel q_1)$ | nat / siklus |
| $\tau$ | "tau" | Perkiraan tunda deteksi rata-rata (Lorden) | detik ($\text{s}$) |
| $\mathrm{ARL}$ | "A-R-L" | *Average Run Length* — rata-rata jumlah siklus hingga alarm palsu | siklus |

### Kelompok C — Ambang Adaptif, Komitmen Per-Koneksi, & Headroom (Subbab 2.5.4 & 2.5.6 — INTI NOVELTY)

| Simbol | Cara Baca Lisan | Pengertian Singkat | Satuan |
|---|---|---|---|
| $K$ | "stok koneksi $K$" | Jumlah koneksi aktif yang sedang berjalan pada router | koneksi |
| $\lambda$ | "lambda" | Laju kedatangan koneksi baru per detik | koneksi / detik |
| $L$ | "umur koneksi $L$" | Rerata durasi hidup satu koneksi ($L = K/\lambda$, Hukum Little) | detik |
| $G$ | "sisa durasi degradasi $G$" | Lama sisa episode gangguan sejak salah pulih / terlambat evakuasi | detik |
| $\mathbb{E}[\min(L,G)]$ | "ekspektasi minimum $L$ dan $G$" | Rerata lamanya satu koneksi benar-benar terdampak degradasi | detik |
| $w_i$ | "bobot jalur $i$" | Pangsa koneksi baru yang diarahkan ke jalur $i$ ($\sum w_i = 1$) | fraksi $[0, 1]$ |
| $c_i$ | "kapasitas jalur $i$" | Kapasitas efektif jalur $i$ (mis. FO 82 Mbps, Starlink 100 Mbps) | Mbps |
| $C_{\text{sehat}}(t)$ | "kapasitas agregat sehat" | Total kapasitas seluruh jalur yang sedang berstatus `SEHAT` | Mbps |
| $B(t)$ | "beban trafik total" | Total *throughput* pelanggan saat waktu $t$ | Mbps |
| $H(t)$ | "headroom $H$" | Fraksi kapasitas cadangan yang masih tersisa di jalur sehat | fraksi $[0, 1]$ |
| $\beta(H)$ | "beta dari $H$" | Bobot kelangkaan kapasitas tertahan; membesar saat $H \to 0$ | koneksi-detik / (Mbps·detik) |
| $\beta_0,\; \varepsilon_H$ | "beta-nol, epsilon-$H$" | Skala konversi satuan & konstanta pengaman agar penyebut tak nol | konstanta $> 0$ |
| $\nu_\downarrow,\; \nu_\uparrow$ | "nu-turun, nu-naik" | Laju terjadinya episode degradasi / pemulihan nyata | kejadian / detik |
| $\tau_{\text{fp}},\; \tau_{\text{ev}}$ | "tau-F-P, tau-E-V" | Durasi rata-rata evakuasi palsu ($\approx$ tunda pulih) & jendela paparan salah pulih ($\approx$ tunda evakuasi) | detik |
| $C_{\text{salah}},\; C_{\text{tunda}}$ | "biaya salah, biaya tunda" | Konsekuensi 1 keputusan keliru & konsekuensi 1 siklus menunda (dalam koneksi-detik / kapasitas-detik, **bukan uang**) | koneksi-detik / kapasitas-detik |

### Kelompok D — Peta Aksi, Minimal-Remap, & Metrik Evaluasi (Subbab 2.5.5 & 2.7.1)

| Simbol | Cara Baca Lisan | Pengertian Singkat | Satuan |
|---|---|---|---|
| $N$ | "jumlah bucket $N$" | Total kelompok hash PCC / nftables (contoh $N=3$ atau $N=6$) | integer |
| $n_i = Q_N(w_i)$ | "kuantisasi $n_i$" | Jumlah bucket bulat yang dialokasikan untuk jalur $i$ ($\sum n_i = N$) | integer |
| $m(t),\; m(t^-)$ | "peta bucket baru & lama" | Pemetaan tiap bucket $j \in \{1,\dots,N\}$ ke jalur WAN sebelum & sesudah transisi | vektor label WAN |
| $E$ | "paparan $E$" | Fraksi beban yang tetap masuk ke jalur buruk saat status `SEHAT` | fraksi / persen |
| $U$ | "kapasitas tertahan $U$" | Fraksi kapasitas jalur sehat yang sengaja ditahan (`DIEVAKUASI`) | fraksi / persen |
| $F$ | "frekuensi rekonfigurasi $F$" | Jumlah perubahan pemetaan bucket (atau transisi status di replay) per jam | perubahan / jam |

---

## 4. Cara Menguji Ulang Sendiri Semua Angka di Folder Ini

Jalankan skrip verifikasi berikut dari akar proyek:

```powershell
.\.venv\Scripts\python.exe pembelajaran_proposal\bedah_rumus_usulan\simulasi_hitung_rumus.py
```

Skrip akan membaca `data_mentah_sampel.csv` secara langsung dan mencetak ulang seluruh perhitungan R1 sampai R9 untuk Anda cocokkan angka demi angka dengan modul `01`–`05`.
