# 06. Validasi dan Jebakan — Apa yang Sudah Terbukti, Apa yang Belum

> **Subbab proposal:** 2.7.3 (uji hipotesis), rekomendasi telaah **R1, R2, R3,
> R7, R9** · **Subbab 07** pembelajaran (skenario & replikasi)

Dokumen ini mencatat **bukti** (dengan cara memeriksanya) dan **jebakan yang
sudah pernah terjadi di mesin ini** — supaya hasil di 05 tidak dikutip lebih
dari yang pantas.

## 1. Replay deterministik — TERBUKTI

Semua kebijakan A/B/C/D berjalan pada deret siklus yang sama; mesin tanpa
`random`, tanpa panggilan jaringan, waktu berasal dari `ts_utc` rekaman.

**Cara memeriksa (dilakukan, hasilnya identik):**

```powershell
$h1 = (Get-FileHash hasil/<stem>_per_siklus.csv -Algorithm SHA256).Hash
python cusum_dua_arah.py --data <file> --calib 300      # run ulang
$h2 = (Get-FileHash hasil/<stem>_per_siklus.csv -Algorithm SHA256).Hash
$h1 -eq $h2   # → True
```

SHA256 run kanonik kecil: `363713DE…30B8682` pada kedua run. Inilah syarat
kontrak replay di proposal (2.3.3) yang dibuktikan pada tingkat kode.

## 2. Jebakan yang sudah dialami mesin ini (regression check)

### 2.1 Indeks transisi tertukar dengan posisi daftar

`policy_metrics` awalnya menerima daftar **status** transisi dan memakai
posisi dalam daftar itu sebagai indeks siklus. Akibatnya tunda/alarm salah:

| Sebelum diperbaiki (file 15 MB) | Sesudah |
|---|---|
| B: alarm_palsu = **55**, tunda 5,3 s | B: alarm_palsu = **0**, tunda 12,0 s |

Alarm palsu 55 pada B (yang notabene tidak mungkin — B hanya pindah saat
`link_bad` berturut) adalah gejala yang menangkap bug. **Pelajaran:** metrik
harus dicek terhadap kontradiksi struktural, bukan hanya terhadap ekspektasi
angka.

### 2.2 Bobot memasukkan interface LAN

Bobot awal dihitung atas **semua** interface (termasuk bridge hotspot 30%),
sehingga E/U tercampur trafik lokal. Diperbaiki: bobot hanya antarmuka objek
probe, ternormalisasi ke 1,0 (0,3216 / 0,3004 / 0,378).

### 2.3 Sapuan ARL terhenti di h = 12

Kandidat awal dibatasi 1–12; pada ether1 ARL target 1440 tidak tercapai di
rentang itu, kandidat maksimum dipilih diam-diam (h = 12, ARL terukur 181/60 —
**target tidak terpenuhi**). Rentang kandidat kini 1–60 dan `arl_terukur`
selalu ditulis di JSON sehingga kegagalan terlihat, tidak tersamar.

## 3. Sensitivitas kalibrasi — TERUKUR, bukan asumsi

File yang sama (`…20261113_050431.jsonl`, 1310 siklus/jalur), dua konfigurasi:

| Konfigurasi | h↓ terpilih (ether1) | ARL terukur | E kebijakan D |
|---|---:|---:|---:|
| `--calib 300 --target-arl 1440` (jendela < target) | 18,0 | 0 alarm di 300 siklus (tak hingga) | **0,09734** — nyaris sama dengan A (0,10122): detektor hampir tidak pernah menyala |
| sapuan terbatas h ≤ 12 (bug 2.3) | 12,0 | 181 (target 1440 gagal) | 0,08252 — lebih agresif, tapi **bukan** kalibrasi yang diminta |

**Kesimpulan operasional:** `--calib` harus **lebih besar** dari `--target-arl`
(disarankan ≥ 1,5×), kalau tidak ARL tidak pernah bisa diukur dan h↓ terlalu
tinggi → E kebijakan adaptif mendekati baseline statis. Run kanonik memakai
`--calib 1500 --target-arl 720` dan menghasilkan E D = 0,01189 vs A = 0,01709
(penurunan 30%).

## 4. Asumsi i.i.d. dan autokorelasi — BELUM diuji di sini (R3)

CUSUM klasik mengasumsikan sampel independen. Data ini tidak independen:

- **Rekonfigurasi satelit periodik 15 detik** (Garcia dkk., 2025) — dengan
  Δt = 6 s, siklus 2–3 beruntun bisa berasal dari fase yang sama;
- **Autokorelasi indikator buruk** diukur oleh
  `Kolektor_Baseline/analyze_periodicity.py` (ACF lag 15 detik, korelasi
  antar-WAN) — jalankan sebelum mempercayai ARL;
- Jika ACF residual signifikan → jalur alternatif: window-limited CUSUM,
  AR-CuSum (P23/P24), atau perbesar Δt agar sampel lebih renggang.

Status: **teridentifikasi, belum divalidasi pada mesin ini.**

## 5. Ground truth tidak ada (semua tunda/alarm bersifat pendekatan)

Data kolektor tanpa label insiden (hujan, obstruksi, putus kabel). Karena itu:

- episode = run `link_bad ≥ 3` siklus (**operasional**),
- tunda = jarak awal episode → transisi pertama **di dalam** episode itu,
- alarm palsu = transisi masuk **di luar** semua episode.

Konsekuensi: episode pendek (< 18 detik) tidak dihitung → "alarm palsu" bisa
sebenarnya deteksi atas degradasi singkat. Untuk klaim final, tambahkan label
insiden manual (log cuaca/waktu gangguan) lalu ulangi perhitungan — tanpa
mengubah mesin, cukup ganti definisi episode (parameter `--ep-min`).

## 6. U dan bobot: batas definisi (R1/R2)

- `U` di mesin ini memakai **pangsa byte konstan** per file, bukan headroom
  H(t) per siklus — jadi U belum menangkap "kapasitas langka memperbesar biaya".
  Untuk itu dibutuhkan utilisasi per interval (counter interface per 10 s sudah
  ada di data — tinggal diolah menjadi utilisasi bila kapasitas kontrak diisi).
- Klaim "**E lebih rendah pada U setara**" tidak boleh diambil dari satu titik.
  Jalankan sapuan `--target-arl` pada beberapa nilai → beberapa titik (E, U, F)
  → plot frontier E–U (R2). Mesin ini sudah menghasilkan bahan bakunya: kolom
  parameter di JSON memuat seluruh konfigurasi tiap run.

## 7. Replikasi & langkah berikutnya (relasi validasi 3 tahap)

| Tahap (proposal baru) | Yang dikerjakan mesin ini |
|---|---|
| 1. **Replay offline** | ✅ inilah bagian ini — kebijakan pada rekaman identik, deterministik |
| 2. **Mode bayangan** | berikutnya: jalankan loop cepat D pada data live dengan `shadow=true`, hitung counterfactual B/C dari stream probe sama (tanpa tulis) |
| 3. **Produksi aktif** | baru setelah gerbang: `write=0` 100% pada tahap 2, lalu rollout jam sepi |

Batasan umum tetap berlaku: satu lokasi (RT/RW Net Buru), tiga jalur, M = 2
target publik — generalisasi ke skala lain belum diklaim (proposal 1.7).

## Cek pemahaman

1. Mengapa `--calib` harus lebih besar dari `--target-arl`?
2. Bagaimana kontradiksi "B punya 55 alarm palsu" bisa menangkap bug indeks?
3. Apa bedanya U pada mesin ini dengan U yang didefinisikan proposal (per
   utilisasi per siklus), dan data apa yang sudah tersedia untuk memperbaikinya?