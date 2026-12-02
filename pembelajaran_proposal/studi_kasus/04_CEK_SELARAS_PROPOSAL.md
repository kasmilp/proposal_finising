# 04. Cek Selaras: `proposal_baru.docx` ↔ `studi_kasus/`

> **Metode:** teks + formula OMML `proposal_baru.docx` diekstrak dari
> `word/document.xml` (paragraf & `<m:t>` math), lalu tiap elemen rumus
> dipadankan dengan padanannya di `02_RUMUS_vs_DATA.md` (R1–R10), definisi di
> `../06_METRIK_EVALUASI.md`, dan implementasi di
> `pembahasan_cusum_kolektor_baseline/cusum_dua_arah.py`.
>
> **Status: SEBAGIAN BESAR SESUAI — inti CUSUM identik; 6 titik perlu
> diselaraskan (tabel §3), 6 titik catatan (bukan konflik).**

---

## 1. Rumus inti yang SESUAI persis

### 1.1 Rekurensi CUSUM dua arah (R2) — identik, termasuk tanda

| Proposal 2.5.3 | Data/studi_kasus (R2) |
|---|---|
| `S_k↓ = max(0, S_{k−1}↓ + l_k)` | `sd = max(0.0, sd + llr)` |
| `S_k↑ = max(0, S_{k−1}↑ − l_k)` | `su = max(0.0, su − llr)` |

Proposal **sudah menulis `−l` untuk arah pemulihan** — sama persis dengan
implementasi. Catatan konvensi tanda di `02_RUMUS_vs_DATA.md` §2 justru
mengonfirmasi: tidak ada perbedaan rumus sama sekali di baris ini.
Verifikasi silang: 0 selisih / 51.097 baris (V4).

### 1.2 Peralihan status & zona penyangga

Proposal: `S_k↓ ≥ h↓` → SEHAT→DIEVAKUASI; `S_k↑ ≥ h↑` → DIEVAKUASI→SEHAT;
di antaranya status dipertahankan (zona penyangga 2.5.4). Kolektor:
cabang persis demikian (`run_policies()` baris 330–360). **SESUAI.**

### 1.3 Ambang asimetris (R3)

Proposal 2.5.4: dua ambang berlawanan, h↑ lebih ketat, diperbarui di loop
lambat sesuai headroom; data: `h_up = asym × h_down`, `asym = 4` → 9/9
jalur rasio persis 4,000 (V3). **Struktur SESUAI**; status "angka asym=4
masih input, bukan output biaya" sudah dipagar di `03_TAHAPAN_PEMBAHASAN.md`
T2/T6 — sama dengan cakupan proposal ("orde-pertama, MDP di luar cakupan",
2.5.4 & batasan 2.1).

### 1.4 ARL & h* (R4)

Proposal 2.5.4: "ARL ≈ e^h siklus dan tunda h/D siklus, ambang optimum
orde-pertama `h* ≈ ln(C_salah·D·ν·Δt / C_tunda)`". Studi kasus R4 memakai
angka sapuan ARL yang sama sebagai bahan diskusi (terukur/e^h ≈ 0,25–0,78)
dan menjelaskan pemilihan h↓ lewat sapuan ARL-simulasi. **Selaras sebagai
teori vs implementasi sementara** — dan proposal sendiri menyatakan
kalibrasi ulang pada Simulation Prototyping, sehingga sapuan target-ARL
(data) adalah placeholder yang sah untuk `h*`.

### 1.5 E–U trade-off & hipotesis H1/H2

Teks H1 proposal (1.4) identik dengan `../07_SKENARIO_DAN_HIPOTESIS.md`:
"E lebih rendah … pada U setara, dengan F lebih rendah"; H2 memuat E +
QoS klien. Angka contoh 2.5.4 (E 1,53%→0,18% dsb., sesi 13/25 November)
adalah **dataset studi pendahuluan lain** (5 sesi, 45 jam) — bukan 3 run di
folder ini; keduanya tidak saling mengklaim (proposal menandainya "Gambar 10
data studi pendahuluan"). **Tidak konflik, jangan dicampur.**

---

## 2. Rumus yang SESUAI dengan catatan

| No | Elemen | Proposal | Data / studi_kasus | Catatan |
|---|---|---|---|---|
| C1 | Tunda τ | `τ ≈ (h/D)·Δt`, `D↓=KL(q1‖q0)`, `D↑=KL(q0‖q1)` (2.5.3) | R5 lama memakai `D ≈ ℓ(2)` | **R5 sudah dipatch** ke definisi KL proposal (lihat §3-baris 7 / `02_RUMUS_vs_DATA.md` §5) |
| C2 | Nilai ilustratif Tabel 5–6 | p1=0,25; h=24,5; ℓ(11)=6,11/8,18; ℓ(lainnya)=−0,288; D=1,31/1,83; τ≈43/197 s | q0,q1,h terukur berbeda (q0 0,0013–0,2222; h↓ 1–18) | Konsisten internal proposal (ℓ(11)=ln(0,75+p1/q₀(11)) cocok dalam toleransi pembulatan q₀ di Tabel 5); proposal menandai "akan dikalibrasi ulang" — angka jangan digabung dengan `01_METRIK_TERUKUR.md` |
| C3 | Skenario E (acuan batas) | 2.6.2: FO utama + failover Starlink | Tidak ada di 3 run | Sudah dipagar di `03_TAHAPAN_PEMBAHASAN.md` T2 |
| C4 | Sensitivitas ×2, ×4, ×8 | 2.6.1 variabel bebas | Data hanya `asym=4` | Satu titik; jangan ditulis "analisis sensitivitas sudah ada" |
| C5 | QoS klien | H2 + 2.6.1 (delay, jitter, loss, throughput) | Tidak ada di run | Sudah dipagar T2/T6 |
| C6 | Bombastis angka E–U proposal (1,53%→0,18%) vs run folder ini (E 0,0119–0,1012) | studi pendahuluan 5 sesi | 3 run kolektor baseline | Berbeda dataset & rasio; keduanya benar untuk dirinya — sebut sumber run tiap kali mengutip |

---

## 3. Titik yang PERLU DISELARASKan (6)

| No | Elemen | Proposal (subbab) | Data / implementasi | Arah penyelarasan |
|---|---|---|---|---|
| **S1** | Interval siklus Δt | 2.5.3: "Δt ≈ 2,3 detik … enam ping berurutan per siklus membuat interval efektif sedikit di atas 2 detik" | `--cycle 6` → `cycle_s: 6` di ketiga run; slot binning `int(ts//6)*6` | Pilih satu: (a) proposal benar (fase aktif nanti pakai 2,3 s) → tulis "baseline memakai Δt=6 s"; atau (b) data benar → koreksi 2.5.3. **Semua hasil τ dalam detik bergantung ini** (τ=h/D·Δt) |
| **S2** | Jendela median RTT | 2.5.3: "melampaui **median 30 sampel** terakhir lebih dari 30 ms" | `--median-window 900` (detik) → RollingRTT 900 s ≈ 150 siklus @6 s | Rumus aturan buruk sama (`hilang ∨ RTT−med>30ms`, margin 30 ms ✓) tapi jendela beda satuan (sampel vs detik). Samakan angka/ketentuan di 2.5.3 |
| **S3** | Model observasi q₁ | 2.5.3: campuran `q1(y) = p1·1{y=11} + (1−p1)·q0(y)`, p1=0,25 | `estimate_q()`: q1 = **laju bit buruk empiris pada siklus berat** (heavy = loss≥50% ∨ RTT>med+100 ms); guard `q1 ≥ q0+0,05` | Dua estimator berbeda. Samakan: tulis di proposal bahwa q1 diestimasi dari siklus berat (p1 adalah bentuk model awal), atau ubah implementasi ke campuran-p1 pada fase Simulation Prototyping |
| **S4** | Bentuk LLR | 2.5.3: "**LLR setiap siklus hanya bernilai dua kemungkinan**": ℓ(11)=ln(1−p1+p1/q₀(11)), ℓ(lainnya)=ln(1−p1)=−0,288 | Data jalan `llr_mode: pola` → **tiga nilai** ℓ(0), ℓ(1), ℓ(2) (V1/V2 terverifikasi); kolektor mendukung keduanya (`--llr-mode pola\|dua`) | Sebut eksplisit mode yang dipakai tiap dataset. Jika proposal mempertahankan "dua kemungkinan", jalur ulang data dengan `--llr-mode dua` atau catat bahwa mode pola adalah generalisasi (bukti kuat hanya pola 11 → sama besar; beda pada b=1) |
| **S5** | Reset saat transisi | 2.5.3: "…ketika `S_k↓≥h↓` (**lalu S↑ di-reset**), dan kembali ke SEHAT ketika `S_k↑≥h↑` (**lalu S↓ di-reset**)" — hanya arah lawan yang disebut | Kolektor me-reset **kedua** statistik (`sd = su = 0.0`) | Redaksional: jika S↓ dipicu lalu tidak direset, saat kembali SEHAT S↓ masih ≥ h↓ → alarm instan (loop). Tulis "**lalu kedua statistik di-reset**" — ini juga yang diverifikasi V4 |
| **S6** | Definisi E | **Ganda dalam proposal sendiri**: 1.4/H1 = "paparan **koneksi** pada jalur terdegradasi"; 2.6.1 = "**porsi beban** pada jalur terdegradasi" | `../06` §2: porsi **koneksi baru**; data: per **siklus probe** (`E_raw = #(SEHAT ∧ buruk)`) | Tetapkan satu definisi kanonik di proposal (disarankan: porsi koneksi baru), lalu catat satuan data = siklus probe pada replay (padanan koneksi baru di fase aktif). "Porsi beban (Mbps)" butuh `connection_stock`/trafik — tidak ada di run ini |

### 3b. Titik selaras lain yang memengaruhi pembacaan F

| No | Elemen | Proposal | Data | Arah |
|---|---|---|---|---|
| **S7** | Definisi F | 2.5.5 + Tabel 4 kol.7 + 2.7.4: F = **frekuensi rekonfigurasi pemetaan kelompok** (bucket_map, berbasis kejadian transisi) | F = **transisi status per jam** (V6/V8); replay tidak menulis PCC → tidak ada bucket_map | Dua hal berbeda pada prinsipnya (satu transisi = satu remap di fase ini, tapi remap juga bisa terjadi tanpa transisi bila bobot berubah di loop lambat). Samakan istilah: `F_status` (replay) vs `F_remap` (fase aktif); `../06` §4 saat ini menulis "perubahan status/pemetaan" — pilih satu atau bedakan eksplisit |
| **S8** | Kalibrasi q₀ | 2.5.3: paruh pertama sesi 17–18 Nov, episode dikeluarkan, **penghalusan Laplace** | `--calib 1500` siklus pertama, `q0 = bad/pairs` (tanpa Laplace terlihat di kode), episode tidak diecualikan | Samakan prosedur kalibrasi (atau catat Laplace hanya untuk Tabel 5) — memengaruhi nilai ℓ dan h↓ |

---

## 4. Verdict

```
SESUAI identik     : CUSUM rekurensi (+tanda −l), peralihan status, zona
                     penyangga, struktur ambang asimetris, ARL/h* sebagai
                     teori, H1/H2, E–U trade-off (7 elemen inti)
SESUAI + catatan   : τ-KL (R5 dipatch), angka ilustratif, skenario E,
                     sensitivitas, QoS, dataset studi pendahuluan (6)
PERLU SELARASKAN   : S1 Δt, S2 jendela median, S3 estimator q1, S4 mode LLR,
                     S5 reset teks, S6 definisi E, S7 definisi F, S8 kalibrasi q0
```

Delapan titik S semuanya **angka/ketentuan operasional atau redaksional**,
bukan struktur rumus — inti matematika proposal (CUSUM, ambang, ARL, biaya)
sudah selaras dengan data dan dengan `02_RUMUS_vs_DATA.md`.

**Urutan perbaikan yang disarankan:** S5 (redaksional, 1 kalimat, paling
berdampak ke kebenaran algoritma) → S6+S7 (definisi metrik, kunci agar semua
tabel E/U/F proposal vs data bisa dibaca searah) → S1+S2 (parameter siklus,
memengaruhi setiap hasil dalam detik) → S3+S4+S8 (prosedur kalibrasi/LLR,
kunci ulang pada Simulation Prototyping).