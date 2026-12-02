# 03. Tahapan Pembahasan Rumus × Data Terukur

> Tujuan file ini: **urutan kerja konkret** supaya pembahasan tiap rumus dengan
> data yang sudah diambil (`01_METRIK_TERUKUR.md`) bisa berjalan terstruktur —
> dari mengunci data hingga menjadi paragraf naskah.
> Ikuti T1→T7 berurutan; tiap tahap punya **keluaran wajib** dan **gerbang
> kualitas** (jangan lanjut sebelum lolos).

Peta cepat:

```
T1 kunci data ──► T2 rangka rumus ──► T3 bukti rumus internal (V1–V4)
                                              │
T4 bukti metrik (V5–V8) ◄─────────────────────┘
        │
        ▼
T5 perbandingan kebijakan ──► T6 kaitkan hipotesis + batasan ──► T7 tulis naskah
```

---

## T1 — Kunci sumber data (provenance)

**Lakukan:**
1. Daftarkan tiga run beserta parameternya (tabel di `01_METRIK_TERUKUR.md` §1)
   sebagai "dataset studi kasus" — sebut kode waktu file, durasi, cycle_s,
   asym, target ARL.
2. Regenerasi ekstrak dan buktikan data tidak berubah:

   ```powershell
   python pembelajaran_proposal/studi_kasus/ambil_metrik.py
   ```

3. Simpan/arsipkan `verifikasi_rumus.csv` — ini tanda tangan keabsahan data.

**Keluaran wajib:** satu paragraf provenance (file, tanggal, durasi, parameter)
+ angka verifikasi terkini.

**Gerbang kualitas:** exit code 0 dan `386/386 COCOK`. Jika ada BEDA → hentikan,
selidiki dulu (biasanya file sumber berubah/terpotong).

---

## T2 — Rangka rumus: baca mana yang dipakai

**Lakukan:** baca empat file rumus, tandai mana yang **sudah bisa diuji dengan
data ini** dan mana yang **belum**:

| Rumus | Sumber | Status uji dengan data ini |
|---|---|---|
| ℓ(b) dari q0,q1 | `../03` §3, `../05` langkah 2 | ✅ bisa (R1) |
| Rekurensi CUSUM S↓/S↑ | `../03` §4, `../05` langkah 3 | ✅ bisa (R2) |
| h↑ = asym·h↓ | `../04` §3 | ✅ bisa (R3) |
| ARL ≈ e^h vs ARL simulasi | `../03` §4 | ✅ bisa sebagai analisis (R4) |
| Tunda ≈ h↓/D | `../03` §4 | ✅ bisa sebagai aproksimasi (R5) |
| E, U, F definisi + agregat bobot | `../06` §2–§7 | ✅ bisa (R6–R8, R10) |
| Episode/tunda/alarm palsu | `../06` §6 | ✅ bisa (R9) |
| Ambang dari **biaya keputusan** (λ, w, L, G, H) | `../05` langkah 4 | ❌ belum — h↓ di data masih hasil sweep ARL, bukan biaya; inilah yang akan diteliti |
| Kuantisasi hash + minimal-remap (F_map) | `../05` langkah 6 | ❌ belum — replay ini tidak menulis PCC |
| QoS klien (delay/jitter/loss/throughput) | `../06` §6 | ❌ belum — tidak ada di dataset |
| Peta aksi SRLG | `../05` langkah 5 | ❌ belum dieksekusi di replay |

**Keluaran wajib:** tabel status uji di atas (boleh disalin ke naskah apa
adanya) — ini pagar kejujuran agar pembahasan tidak menclaim hal yang belum
terukur.

**Gerbang kualitas:** tidak ada rumus masuk kolom "bisa" tanpa padanan field
data di `02_RUMUS_vs_DATA.md`.

---

## T3 — Bukti rumus internal (V1–V4)

**Lakukan:** buka `verifikasi_rumus.csv`, saring `cek` mulai V1–V4, lalu
tulis ringkasan: rumus mana yang terbukti identik dengan data mentah.

**Angka siap pakai:**
- V1 struktur linear ℓ(b): 27/27 COCOK.
- V2 ℓ dari q0,q1: 8/8 COCOK (1 jalur dilewati karena q0 = 0,0000 akibat
  pembulatan JSON — sebutkan, jangan disembunyikan).
- V3 h↑ = 4·h↓: 9/9 COCOK, rasio persis 4,000.
- V4 rekurensi CUSUM: 9/9 COCOK, **0 selisih dari 51.097 baris** CSV.

**Pembahasan yang benar untuk tiap temuan** (pola: rumus → angka → makna):
- "Rekurensi CUSUM pada 51.097 baris data mentah tidak menyimpang satu pun
  dari `S(t) = max(0, S(t−1) ± ℓ)` — jejak statistik yang kita bahas di
  §analisis memang keluaran rumus itu sendiri, bukan perhitungan terpisah."
- "h↑/h↓ = 4,000 di sembilan jalur — asimetri yang dibahas sebagai 'usulan'
  pada data ini berupa parameter input `asym=4`, bukan hasil optimasi biaya;
  statusnya masih dasar pembanding (simetri C vs asimetris D)."

**Gerbang kualitas:** tiap klaim "rumus cocok" memuat jumlah cek + angka
contoh; tidak ada klaim tanpa baris `verifikasi_rumus.csv`.

---

## T4 — Bukti metrik (V5–V8): E/U/F dari data mentah

**Lakukan:**
1. Saring V5–V8 di `verifikasi_rumus.csv` → 297 + 36 cek COCOK.
2. Ambil satu contoh hitung ulang penuh (R6 di `02_RUMUS_vs_DATA.md`):
   E(A, run 1130) = 39,3349/1511,4261 = 0,026025 ≈ JSON 0,02603.
3. Catat toleransi yang dipakai dan penyebabnya (daftar di akhir
   `02_RUMUS_vs_DATA.md` §9) — ini yang membuat klaim "terverifikasi" bisa
   dipertahankan saat ditanya penguji.

**Keluaran wajib:** paragraf "metrik E/U/F diperiksa ulang dari baris CSV
mentah (E_raw/U_raw integer persis 72/72; F dari timestamp 36/36; agregat
bobot 36/36)".

**Gerbang kualitas:** setiap angka yang akan dikutip di naskah sudah ada di
`metrik_terukur.csv` — jangan ketik ulang dari JSON manual.

---

## T5 — Perbandingan kebijakan (inti pembahasan)

**Lakukan:**
1. Bawa tabel `01_METRIK_TERUKUR.md` §2 (tiga run) ke meja kerja.
2. Susun perbandingan per metrik, lintas run, dengan pola fakta §4 sebagai
   pemandu. Urutan diskusi yang disarankan:

   | Urut | Bandingkan | Yang boleh diklaim (didukung data) | Yang TIDAK boleh diklaim |
   |---|---|---|---|
   | 1 | F: B vs C/D | B selalu 10–100× lebih flapping (30,75/2,11/2,53 vs 0,9/1,56/0,28); C=D | "D lebih stabil dari C" — F C dan D identik di semua run |
   | 2 | E: A vs D | E(D) ≤ E(A) di semua run (0,09734<0,10122; 0,01189<0,01709; 0,02526<0,02603) | "penurunan E besar" — selisih kecil (1–30%); sebut persentasenya apa adanya |
   | 3 | E/U: B vs D | B E terendah tapi U tertinggi di run 1113 (0,05705 dengan U 0,04126) — trade-off E–U nyata | "B terbaik" — B dibaca pada U setara, bukan E mentah |
   | 4 | C vs D | U(D) > U(C) dengan E,F ≈ sama — konsekuensi h↑=4·h↓ (pemulihan lebih hati-hati menahan kapasitas) | "asimetri menurunkan E" — di replay ini E(C)=E(D) di run 1130 dan selisih kecil di run lain |
   | 5 | Deteksi: episode terdeteksi | C/D mendeteksi 1/74, 25/43, 1/19 episode; tunda 10,8–18 s | "deteksi lengkap" — justru banyak episode lolos (trade-off stabilitas vs respons) |
   | 6 | Alarm palsu | C/D 1–6 vs B 0 — konsisten dengan target ARL besar | "tanpa alarm palsu" |

3. Catat variabel yang tidak terkontrol (cuaca, jam, bobot byte beda antar
   run) → rujuk stratifikasi `../07` §6.

**Keluaran wajib:** matriks klaim (kolom "boleh diklaim" vs "tidak") minimal
6 baris — inilah bahan langsung untuk §hasil pembahasan.

**Gerbang kualitas:** setiap klaim punya angka + nama run; tidak ada klaim
lintas-run tanpa menyebut parameter yang beda (target ARL 1440 vs 720).

---

## T6 — Kaitkan ke hipotesis + daftar batasan

**Lakukan:**
1. Petakan temuan T5 ke hipotesis `../07` §4:

   | Hipotesis | Bandingkan | Status dari data ini |
   |---|---|---|
   | H1 (E lebih rendah pada U setara, F lebih rendah) | D vs B, D vs C | **Parsial**: F(D) ≪ F(B) jelas; E(D) ≤ E(C) selisih kecil; U(D) > U(C) → analisis E pada U setara (frontier `../06` §8) masih perlu titik ambang tambahan |
   | H2 (E turun + QoS klien membaik) | D vs A | **Sebagian**: E(D) < E(A) semua run; **QoS tidak ada di dataset** → H2 belum lengkap |
   | H0 (tidak beda signifikan) | uji pasangan | **Belum bisa diuji** — butuh data per jam/stratifikasi untuk paired test (`../07` §5) |

2. Tulis daftar batasan wajib (semua dari data ini, bukan generik):
   - Replay offline, bukan mode aktif (`../07` §2 tahap 1).
   - `asym=4` masih input, bukan output optimasi biaya.
   - E/U dihitung per siklus probe, bukan per koneksi/mbps (lihat R6).
   - Episode pendek (≥18 detik) banyak lolos dari ambang besar → jangan
     menyimpulkan "deteksi buruk" tanpa membandingkan target ARL.
   - Run 1113 berdurasi 2,21 jam dengan target ARL 1440 → bobot statistik
     paling lemah; tandai saat mengutip.
   - Belum ada: QoS klien, F_map/kuantisasi, peta aksi SRLG, mode bayangan.

**Keluaran wajib:** tabel hipotesis–status + daftar batasan (siap jadi
subbab "keterbatasan").

**Gerbang kualitas:** tidak ada kalimat "membuktikan H1/H2" — status yang
benar: parsial / sebagian / belum.

---

## T7 — Tulis naskah: template dan contoh paragraf

**Template** (pakai untuk setiap rumus yang dibahas):

```
[1 rumus]   Bentuk eksak + nomor subbab sumber.
[2 simbol]  Arti tiap simbol dalam konteks data ini (satu baris).
[3 angka]   Nilai terukur + file run + jumlah verifikasi.
[4 makna]   Apa artinya bagi keputusan/jaringan (satu-dua kalimat).
[5 batasan] Batasan pengukuran (jika ada) — selalu diakhiri begini.
```

**Contoh jadi — R2 (rekurensi CUSUM):**

> Statistik CUSUM diperbarui tiap siklus menurut S(t) = max(0, S(t−1) + ℓ(t))
> dengan alarm saat S ≥ h↓ pada status SEHAT dan S ≥ h↑ pada status
> DIEVAKUASI (subbab 2.5.3). Pada rekaman baseline 30 November 2026
> (cycle 6 detik, 12.011 siklus), kolom jejak S_down_D/S_up_D terekam persis
> mengikuti rekurensi tersebut: 0 selisih pada 51.097 baris uji silang
> (verifikasi_rumus.csv, cek V4). Dengan demikian seluruh analisis transisi
> dan metrik E/U/F di bawah berasal dari keluaran rumus yang sama dengan yang
> dibahas di teori — bukan perhitungan ulang yang terpisah. Catatan: pada
> pemulihan, bukti pemulihan dipakai sebagai −ℓ karena kolom llr selalu
> berupa log(buruk/normal); ini konvensi tanda, bukan perbedaan rumus.

**Contoh jadi — R5 (tunda vs h↓/D):**

> Pendekatan orde-pertama memberi tunda deteksi rata-rata ≈ h↓/D dengan D ≈
> ℓ(11) (subbab 2.5.3). Untuk ether2-ISP-B pada run 30 November: h↓ = 17 dan
> ℓ(2) = 5,526 nat/siklus → h↓/D ≈ 3,1 siklus ≈ 18,5 detik, sedangkan tunda
> terukur 12,0 detik (2 siklus). Aproksimasi ini menangkap orde yang benar —
> deteksi dalam hitungan siklus, bukan menit — namun bukan identitas numerik,
> karena mengabaikan pola campuran b∈{0,1,2} pada awal episode dan penjepitan
> max(0,·); angka terukur yang dipakai sebagai acuan analisis.

**Keluaran wajib:** tiap rumus "bisa" dari T2 punya minimal satu paragraf
ber-template; daftar batasan T6 tertanam di paragraf yang relevan.

**Gerbang kualitas (akhir, sebelum naskah dikirim):**
- Setiap angka ada sumbernya (run + CSV/JSON/`verifikasi_rumus.csv`).
- Tidak ada klaim melebihi status uji di T2.
- Istilah konsisten dengan `../01_SINGKATAN.md`; rumus konsisten dengan
  `02_RUMUS_vs_DATA.md` (termasuk catatan konvensi tanda dan satuan per
  siklus).
- Angka tidak diketik manual dari JSON — kutip dari `metrik_terukur.csv`
  agar selalu sama dengan hasil regenerasi.