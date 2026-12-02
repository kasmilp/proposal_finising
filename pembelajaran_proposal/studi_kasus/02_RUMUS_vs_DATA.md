# 02. Pemetaan Rumus ↔ Data (selaraskan rumus dengan data terukur)

> Setiap baris: **rumus di naskah pembelajaran → bentuk eksak → field data →
> verifikasi angka**. Semua cek dijalankan `ambil_metrik.py` dan dicatat di
> `verifikasi_rumus.csv` — total **386/386 COCOK**.
> Sumber rumus: `../03_DETEKSI_PERUBAHAN.md` (LLR, CUSUM, ARL, tunda),
> `../04_HISTERESIS.md` (h↑ > h↓), `../05_ALGORITMA_DIKEMBANGKAN.md`
> (langkah 2–4), `../06_METRIK_EVALUASI.md` (E, U, F).

---

## Tabel pemetaan utama (R1–R10)

| No | Rumus (sumber) | Field data | Cek | Hasil |
|---|---|---|---|---|
| R1 | LLR pola `../03` §3, `../05` langkah 2 | `q0, q1, llr_b0..b2` | V1 27 + V2 8 | 35/35 COCOK |
| R2 | Rekurensi CUSUM dua arah `../03` §4, `../05` langkah 3 | `S_down_D, S_up_D, status_D` (CSV per siklus) | V4 9 | 9/9 COCOK — **0 selisih di 51.097 baris** |
| R3 | Ambang asimetris `../04` §3, `../05` langkah 4 | `h_down, h_up, asym` | V3 9 | 9/9 COCOK (h↑ = 4·h↓ persis) |
| R4 | ARL ≈ e^h & pemilihan h↓ `../03` §4 | `sapuan[].h/arl, target_arl_cycles, arl_terukur` | analisis angka | konsisten orde — lihat §4 |
| R5 | Tunda τ ≈ (h/D)·Δt, D=KL `../03` §4, proposal 2.5.3 | `tunda_rata2_detik, h_down, h_up, q0, q1` | analisis angka | teoretis 103 s vs terukur 12 s vs D-episode 18,5 s — lihat §5 |
| R6 | E = koneksi baru pada jalur buruk `../06` §2/§7 | `E_raw, n, bobot_byte` | V5 36 + V8 12 | 48/48 COCOK |
| R7 | U = kapasitas sehat tertahan `../06` §3/§7 | `U_raw, n, bobot_byte` | V5 36 + V8 12 | 48/48 COCOK |
| R8 | F = perubahan per jam `../06` §4/§7 | `transisi, durasi_jam` (per jalur: ts CSV) | V6 36 + V8 12 | 48/48 COCOK |
| R9 | Episode/tunda/alarm palsu `../06` §6 | `buruk, status_*, ep_min, cycle_s` | V5 108 + V7 45 | 153/153 COCOK |
| R10 | Bobot agregat E/U `cusum_dua_arah.py` baris 516–518 | `bobot_byte × siklus` | V8 E/U 24 | 24/24 COCOK |

---

## 1. R1 — LLR pola pengamatan

**Rumus eksak** (`llr_table()` pola Bernoulli, skrip kolektor baris 260–266):

```
ℓ(b) = [b·ln q1 + (M−b)·ln(1−q1)] − [b·ln q0 + (M−b)·ln(1−q0)]
     = b·α + (M−b)·β    dengan  α = ln(q1/q0),  β = ln((1−q1)/(1−q0))
```

b = jumlah target buruk dari M target (M=2 → b ∈ {0,1,2}).

**Verifikasi angka** — run `20261130`, ether1-ISP-A: q0 = 0,0296, q1 = 0,5484:

| b | hitung dari q | data JSON | selisih |
|---|---|---|---|
| 0 | 2·ln(0,4516/0,9704) = **−1,530** | −1,530 | 0 |
| 1 | ln(0,5484/0,0296) + β = **2,155** | 2,155 | 0 |
| 2 | 2·ln(0,5484/0,0296) = **5,838** | 5,840 | 0,002 (pembulatan) |

Dua cek: **V1** struktur linear ℓ(b) = b·α + (M−b)·β memakai ℓ tersimpan saja
(27/27 COCOK); **V2** α,β dari q0,q1 (8/8 COCOK — satu jalur dilewati karena
q0 = 0,0000 pada JSON run 1113 ISP-C, akibat pembulatan 4 desimal, sehingga
ln(q1/q0) tidak terbentuk dari q tersimpan; struktur linernya tetap V1 COCOK).

**Catatan konvensi:** `../05` dan proposal 2.5.3 (Tabel 6) menulis LLR **dua
nilai** — ℓ(lainnya) = ln(1−p1) = −0,288, ℓ(11) = 6,11/8,18 (p1 = 0,25) —
sedangkan data ini memakai `llr_mode=pola` → nilai per b seperti tabel
`../05` langkah 2 (bukan per pola 00/10/01/11). Kesamaan: tetap satu nilai
besar positif untuk "kedua target buruk" vs nilai kecil untuk sisanya.
Mode yang dipakai tiap dataset wajib disebut — lihat
`04_CEK_SELARAS_PROPOSAL.md` S4.

---

## 2. R2 — Rekurensi CUSUM dua arah

**Rumus eksak** (`run_policies()`, skrip kolektor baris 330–360):

```
saat SEHAT:      S↓ = max(0, S↓ + ℓ);   jika S↓ ≥ h↓ → DIEVAKUASI, reset S↓=S↑=0
saat DIEVAKUASI: S↑ = max(0, S↑ − ℓ);   jika S↑ ≥ h↑ → SEHAT,     reset S↓=S↑=0
```

**Selaraskan tanda dengan naskah:** `../05` langkah 3 menulis
`S↑(baru) = max(0, S↑(lama) + LLR)`. Keduanya sama — di naskah LLR untuk arah
pemulihan dibaca sebagai bukti pemulihan (log peluang sehat/buruk = −ℓ),
sedangkan kolom data `llr` selalu ℓ = log(buruk/normal), maka implementasinya
memakai `−ℓ`. **Bukan perbedaan rumus, hanya konvensi tanda** — dicatat agar
saat pembahasan tidak terkesan mengubah rumus.

**Verifikasi:** tiap baris CSV per siklus diprediksi dari baris sebelumnya
(memakai ℓ yang sama persis seperti skrip asli) lalu dibandingkan dengan
`S_down_D`, `S_up_D`, `status_D` yang terekam:

- **9/9 jalur COCOK — 0 selisih dari 51.097 baris** (memakai ℓ yang sama persis
  seperti skrip asli; toleransi drift 5e-5/siklus karena `llr` di CSV dibulatkan
  4 desimal; selisih maksimum teramati masih di bawah toleransi dasar 0,005).

Artinya: kolom jejak CSV benar-benar hasil rekurensi CUSUM di atas — data dan
rumus satu artefak, bukan dua perhitungan terpisah.

---

## 3. R3 — Ambang asimetris h↑ = asym · h↓

**Rumus:** `../04` §3 (h↑ > h↓, pemulihan lebih ketat), `../05` langkah 4.
Implementasi: `h_up = round(asym * h_down, 2)` dengan `asym = 4`.

**Verifikasi (9/9 persis):**

| Run | ISP-A | ISP-B | ISP-C |
|---|---|---|---|
| 1113 | 18 → 72 | 17 → 68 | 1 → 4 |
| 1117 | 16,5 → 66 | 10 → 40 | 6 → 24 |
| 1130 | 18 → 72 | 17 → 68 | 7,5 → 30 |

Rasio h↑/h↓ = 4,000 di semua jalur (`metrik_per_jalur.csv` kolom
`rasio_hup_hdown`). Catatan jujur: nilai `asym=4` pada data ini masih
**parameter input** (bukan hasil turunan biaya + headroom); itu bagian yang
akan diuji di penelitian (H1) — jangan ditulis seolah data sudah membuktikan
asimetri-optimal.

---

## 4. R4 — ARL: e^h (klasik) vs ARL simulasi (data)

**Rumus klasik** `../03` §4: ARL alarm palsu ≈ e^h.
**Implementasi** (`sweep_h_down()`, baris 279–297): h↓ = **h terkecil** dari
kandidat {1, 1,5, …, 60} yang membuat **ARL simulasi** pada sekuens LLR
kalibrasi ≥ `target_arl_cycles` (720 atau 1440) — ARL dihitung langsung
dengan menjalankan CUSUM, bukan dari e^h.

**Perbandingan angka** (sapuan run `20261130`, ether3-ISP-C):

| h | ARL terukur (sapuan) | e^h | rasio terukur/e^h |
|---|---|---|---|
| 6,0 | 314,8 | 403,4 | 0,78 |
| 6,5 | 419,7 | 665,1 | 0,63 |
| **7,5 (dipilih)** | **1.247** | 1.808,0 | 0,69 |

ISP-A run `20261130`: h=6,0 → 123,8 dan h=6,5 → 165,1 (rasio 0,31 dan 0,25);
h↓ = 18 dipilih karena di atasnya belum ada alarm palsu di kalibrasi
(`arl_terukur = null` → ARL ≥ panjang kalibrasi ≈ 4.001 siklus, memenuhi
target 720).

**Interpretasi untuk pembahasan:** e^h adalah orde-ekspektasi untuk LLR
kontinu tanpa penjepitan; data ini LLR diskret dengan drift negatif kuat di
keadaan normal → ARL terukur **lebih rendah dari e^h tetapi tetap
eksponensial naik dengan h**. Yang dipakai sistem adalah ARL simulasi, sehingga
jaminan target ARL berlaku empiris. Jangan menulis "ARL = e^h" sebagai identitas
— tulis sebagai aproksimasi orde.

---

## 5. R5 — Tunda deteksi τ ≈ (h/D)·Δt

**Rumus** `../03` §4 dan **proposal 2.5.3**: τ ≈ (h/D)·Δt, dengan
`D↓ = KL(q1 ‖ q0)` dan `D↑ = KL(q0 ‖ q1)` (dalam nat per siklus), Δt = cycle_s.

**Hitung dari data run `20261130`, ether2-ISP-B** (q0 = 0,0299, q1 = 0,4747,
Δt = 6 s, h↓ = 17):

```
D↓ = KL(q1‖q0) = 0,4747·ln(0,4747/0,0299) + 0,5253·ln(0,5253/0,9701)
    = 1,313 − 0,322 = 0,99 nat/siklus
τ↓ teoretis = (17 / 0,99) × 6 s ≈ 103 s
τ↓ terukur  = 12,0 s (2 siklus)
```

**Selaraskan (dua angka, jangan satu):**
- τ KL ≈ 103 s memakai **rerata sekuens q1** — dihitung atas campuran semua
  pola (00/10/01/11), sehingga bukti per siklus di bawah rerata.
- Episode degradasi **nyata** didominasi pola 11 → bukti per siklus
  mendekati ℓ(2) = 5,526 nat. Dengan D efektif episode:
  τ↓ ≈ (17/5,526) × 6 s ≈ 18,5 s — orde yang sama dengan 12 s terukur
  (selisih faktor ~1,5; pendekatan orde-pertama mengabaikan pola campuran
  awal episode dan penjepitan max(0,·)).
- Pembahasan menulis **τ teoretis KL (rumus proposal) + τ dengan D episode +
  angka terukur sebagai acuan** — jangan menyajikan h/ℓ(2) seolah itu rumus
  proposal (ℓ(2) hanya salah satu kontribuen KL).

Pembanding internal proposal: Tabel 6 (h = 24,5; D↓ = 1,31; Δt = 2,3 s) →
τ ≈ (24,5/1,31)×2,3 ≈ 43 s ✓ konsisten dengan rumus yang sama. Perhatikan Δt
beda antara proposal (2,3 s) dan data (6 s) — lihat `04_CEK_SELARAS_PROPOSAL.md`
S1; setiap τ dalam detik bergantung padanya.

---

## 6. R6 & R7 — E dan U dari data (hitung ulang)

**Definisi operasional** (`policy_metrics()`, baris 395–398):

```
E_raw = #(siklus: status = SEHAT  dan  link_bad = 1)
U_raw = #(siklus: status = DIEVAKUASI  dan  link_bad = 0)
E agregat = Σ(wᵢ·E_rawᵢ) / Σ(wᵢ·nᵢ)      U agregat = Σ(wᵢ·U_rawᵢ) / Σ(wᵢ·nᵢ)
   wᵢ = bobot_byte jalur i,  nᵢ = jumlah siklus jalur i
```

**Verifikasi angka** — run `20261130`, kebijakan A:

```
numerator   = 0,1307·131 + 0,1093·129 + 0,1375·59   = 39,3349
denominator = 0,1307·4001 + 0,1093·4003 + 0,1375·4007 = 1511,4261
E            = 0,026025  →  JSON 0,02603   ✓
```

kebijakan B: `0,1307·21 + 0,1093·17 = 4,6028 / 1511,4261 = 0,003045` →
JSON 0,00305 ✓. Toleransi V8 = 2×10⁻⁵ karena `bobot_byte` di JSON dibulatkan
4 desimal.

**Selaraskan definisi naskah ↔ data (penting untuk ditulis jujur):**

- `../06` §2 mendefinisikan E pada **koneksi baru**; data replay ini menghitung
  per **siklus probe** (siklus buruk saat status masih SEHAT). Keduanya
  setara-bentuk (porsi paparan pada jalur yang dinilai buruk), tetapi satuan
  berbeda — saat menulis, sebut "E diukur per siklus probe pada replay
  (padanan koneksi baru di sistem aktif)".
- `../06` §3 U = kapasitas sehat tertahan; data memakai proxy siklus
  (DIEVAKUASI tapi tidak buruk) — setara secara proporsi, bukan dalam satuan
  Mbps (Mbps baru bisa dihitung bila tersedia data kapasitas kontrak).

Hitung ulang E_raw/U_raw **per baris CSV** terhadap JSON per jalur: **72/72
COCOK** (V5_E_raw + V5_U_raw, nilai integer persis).

---

## 7. R8 — F = perubahan status per jam

**Definisi** `../06` §4/§7: F = jumlah perubahan status per jam.

```
F per jalur = transisi / durasi_jam jalur (dari timestamp CSV)
F agregat   = Σ transisi / durasi_jam run
```

**Verifikasi angka:** run `20261130` kebijakan B: 18 transisi / 7,11 jam =
2,5317 → JSON **2,53** ✓; kebijakan C/D: 2/7,11 = 0,2813 → **0,28** ✓.

- V6 (per jalur, dari timestamp CSV): 36/36 COCOK, toleransi 0,002.
- V8 (agregat): 12/12 COCOK, toleransi 1% relatif karena `durasi_jam` di JSON
  dibulatkan 2 desimal — contoh run 1113 B: 68/2,21 = 30,769 vs JSON 30,75
  (durasi sebenarnya ≈ 2,2117 jam), selisih murni pembulatan.

---

## 8. R9 — Episode, tunda, alarm palsu

**Definisi data** (`episodes()` + `policy_metrics()` baris 385–405), selaras
dengan `../06` §6:

| Konsep naskah | Definisi operasional | Cek |
|---|---|---|
| Episode degradasi | run `link_bad ≥ ep_min` (3 siklus = 18 detik) | V5_episode 36/36 |
| Tunda evakuasi | rata-rata (indeks transisi − indeks awal episode) × cycle_s | V7 36/36 + agregat 9/9 |
| Alarm palsu | transisi **masuk** DIEVAKUASI di luar episode | V5_alarm_palsu 36/36 |
| Episode terdeteksi | episode yang punya transisi masuk di dalamnya | V5 36/36 |

Semua dihitung ulang dari CSV per siklus dan dibandingkan dengan JSON per
jalur: **153/153 COCOK** (persis, tanpa toleransi — besaran integer).

---

## 9. Ringkasan status verifikasi

| Kelompok cek | Jumlah | Status |
|---|---|---|
| V1–V3 (rumus internal: LLR, tanda rekurensi, h↑) | 44 | 44/44 COCOK |
| V4 (rekurensi CUSUM baris demi baris) | 9 | 9/9 COCOK — 0/51.097 baris selisih |
| V5–V7 (metrik dari mentah vs JSON) | 297 | 297/297 COCOK |
| V8 (agregat bobot) | 36 | 36/36 COCOK |
| **Total** | **386** | **386/386 COCOK** |

Sumber ketidakcocokan yang ditolak dengan toleransi transparan (bukan
diabaikan): pembulatan `q` 4 desimal (V2, skala 5e-5/k), pembulatan bobot
4 desimal (V8 E/U, 2e-5), pembulatan `durasi_jam` 2 desimal (V8 F, 1%),
pembulatan `llr` CSV 4 desimal (V4, drift 5e-5/siklus).