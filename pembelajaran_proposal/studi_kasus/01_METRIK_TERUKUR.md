# 01. Metrik Terukur (sudah diambil dari data)

> **Sumber:** `pembahasan_cusum_kolektor_baseline/hasil/*_ringkasan.json` +
> `*_per_siklus.csv` — diekstrak oleh `ambil_metrik.py` ke
> `metrik_terukur.csv` dan `metrik_per_jalur.csv`.
> **Definisi metrik:** `../06_METRIK_EVALUASI.md`; definisi operasional persis
> ada di `pembahasan_cusum_kolektor_baseline/cusum_dua_arah.py`
> (`policy_metrics()`, baris 380–407).

Semua angka di sini **sudah diverifikasi silang** terhadap data mentah:
`verifikasi_rumus.csv` → 386/386 COCOK.

---

## 1. Parameter tiga run rekaman

| Run (kode waktu) | Durasi | cycle_s | asym (h↑/h↓) | target ARL | ep_min | Probe terpakai |
|---|---|---|---|---|---|---|
| `20261113_050431` | 2,21 jam | 6 s | 4 | **1440 siklus** | 3 | 1.310–1.312 siklus/jalur |
| `20261117_181759` | 19,89 jam | 6 s | 4 | 720 siklus | 3 | 11.718–11.728 siklus/jalur |
| `20261130_185345` | 7,11 jam | 6 s | 4 | 720 siklus | 3 | 4.001–4.007 siklus/jalur |

Kebijakan yang dibandingkan (A–D, definisi di `../07_SKENARIO_DAN_HIPOTESIS.md` §1):

| Kode | Kebijakan |
|---|---|
| A | PCC statis (selalu SEHAT) — baseline |
| B | Histeresis k-sampel-berturut |
| C | CUSUM dua arah simetris (h↑ = h↓) |
| D | **Usulan** — CUSUM dua arah asimetris (h↑ = 4·h↓) |

---

## 2. Metrik agregat per run (sudah diambil)

### Run `20261113_050431` — 2,21 jam, target ARL 1440

| Kebijakan | E | U | F /jam | Transisi | Alarm palsu | Episode terdeteksi / 74 | Tunda (s) |
|---|---|---|---|---|---|---|---|
| A | 0,10122 | 0,0 | 0,0 | 0 | 0 | 0 / 74 | — |
| B | 0,05705 | 0,04126 | 30,75 | 68 | 0 | 68 / 74 | 12,0 |
| C | 0,09986 | 0,00551 | 0,9 | 2 | 1 | 1 / 74 | 18,0 |
| D | 0,09734 | 0,02561 | 0,9 | 2 | 1 | 1 / 74 | 18,0 |

### Run `20261117_181759` — 19,89 jam, target ARL 720

| Kebijakan | E | U | F /jam | Transisi | Alarm palsu | Episode terdeteksi / 43 | Tunda (s) |
|---|---|---|---|---|---|---|---|
| A | 0,01709 | 0,0 | 0,0 | 0 | 0 | 0 / 43 | — |
| B | 0,01247 | 0,00238 | 2,11 | 42 | 0 | 42 / 43 | 12,0 |
| C | 0,01247 | 0,0069 | 1,56 | 31 | 6 | 25 / 43 | 10,8 |
| D | 0,01189 | 0,02874 | 1,56 | 31 | 6 | 25 / 43 | 10,8 |

### Run `20261130_185345` — 7,11 jam, target ARL 720

| Kebijakan | E | U | F /jam | Transisi | Alarm palsu | Episode terdeteksi / 19 | Tunda (s) |
|---|---|---|---|---|---|---|---|
| A | 0,02603 | 0,0 | 0,0 | 0 | 0 | 0 / 19 | — |
| B | 0,02385 | 0,00305 | 2,53 | 18 | 0 | 18 / 19 | 12,0 |
| C | 0,02526 | 0,00307 | 0,28 | 2 | 1 | 1 / 19 | 12,0 |
| D | 0,02526 | 0,00792 | 0,28 | 2 | 1 | 1 / 19 | 12,0 |

---

## 3. Parameter per jalur — ambang, LLR, bobot

### Run `20261113_050431`

| Jalur | Siklus | q0 | q1 | ℓ(0) | ℓ(1) | ℓ(2) | h↓ | h↑ | ARL terukur |
|---|---|---|---|---|---|---|---|---|---|
| ether1-ISP-A | 1.310 | 0,1541 | 0,4643 | −0,914 | 0,646 | 2,206 | 18,0 | 72,0 | — (tanpa alarm palsu) |
| ether2-ISP-B | 1.308 | 0,2222 | 0,6111 | −1,386 | 0,318 | 2,023 | 17,0 | 68,0 | — |
| ether3-ISP-C | 1.312 | 0,0000 | 0,0500 | −0,103 | 17,676 | 35,455 | 1,0 | 4,0 | — |

### Run `20261117_181759`

| Jalur | Siklus | q0 | q1 | ℓ(0) | ℓ(1) | ℓ(2) | h↓ | h↑ | ARL terukur |
|---|---|---|---|---|---|---|---|---|---|
| ether1-ISP-A | 11.719 | 0,0147 | 0,4457 | −1,151 | 2,838 | 6,826 | 16,5 | 66,0 | — |
| ether2-ISP-B | 11.718 | 0,0164 | 0,4766 | −1,262 | 2,741 | 6,744 | 10,0 | 40,0 | 1.075 |
| ether3-ISP-C | 11.728 | 0,0013 | 0,9765 | −7,501 | 2,844 | 13,189 | 6,0 | 24,0 | — |

### Run `20261130_185345`

| Jalur | Siklus | bobot_byte | q0 | q1 | ℓ(0) | ℓ(1) | ℓ(2) | h↓ | h↑ | ARL terukur |
|---|---|---|---|---|---|---|---|---|---|---|
| ether1-ISP-A | 4.001 | 0,1307 | 0,0296 | 0,5484 | −1,530 | 2,155 | 5,840 | 18,0 | 72,0 | — |
| ether2-ISP-B | 4.003 | 0,1093 | 0,0299 | 0,4747 | −1,227 | 2,150 | 5,526 | 17,0 | 68,0 | — |
| ether3-ISP-C | 4.007 | 0,1375 | 0,0175 | 0,4304 | −1,090 | 2,657 | 6,405 | 7,5 | 30,0 | 1.247 |

"ARL terukur —" = tidak ada alarm palsu pada kalibrasi, jadi ARL ≥ panjang
sekuens kalibrasi (di JSON bernilai `null`). Pemilihan h↓ dijelaskan di
`02_RUMUS_vs_DATA.md` R4.

---

## 4. Pola fakta yang terlihat di data (bahan pembahasan T5)

1. **F (flapping): B selalu jauh tertinggi** — 30,75 / 2,11 / 2,53 per jam,
   sedangkan C dan D sama-sama turun tajam (0,9 / 1,56 / 0,28). Konsisten di
   ketiga run.
2. **E: D ≤ C ≤ A** di semua run (selisih kecil: 0,09734 vs 0,09986 vs
   0,10122; 0,01189 vs 0,01247 vs 0,01709; 0,02526 = 0,02526 < 0,02603).
   **B mempunyai E terendah tetapi U tertinggi** (0,04126 pada run 1113) —
   inilah trade-off E–U: E kecil B dibeli dengan kapasitas sehat tertahan.
3. **U: D lebih besar dari C** (0,02561 vs 0,00551; 0,02874 vs 0,0069;
   0,00792 vs 0,00307) dengan E dan F hampir sama — konsekuensi langsung
   h↑ = 4·h↓ (pemulihan lebih hati-hati → jalur lebih lama berstatus
   DIEVAKUASI).
4. **Episode terdeteksi C/D rendah** (1/74, 25/43, 1/19): dengan ambang besar
   + episode pendek (≥3 siklus = 18 detik), banyak episode lolos tanpa
   transisi — ini titik diskusi penting di T6 (deteksi vs stabilitas).
5. **Alarm palsu C/D ada** (1, 6, 1) tetapi B 0 pada semua run; tunda rata-rata
   C/D 10,8–18 detik = 2–3 siklus.
6. **Bobot byte berbeda antar run** (mis. ISP-A 0,3199 → 0,1307): bobot
   dihitung dari trafik pada masing-masing rekaman, dipakai untuk E/U agregat
   (lihat R8 di `02_RUMUS_vs_DATA.md`).