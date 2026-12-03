# 04. Formulasi Matematis

> **Subbab sumber:** 2.5.3 (hlm 21–23), 2.5.4 (hlm 22–23), 2.5.5 (hlm 24), 2.5.6 (hlm 24–25).
> **Tabel rujukan:** Tabel 5 (kalibrasi q₀) dan Tabel 6 (LLR, divergensi, tunda).
> **Prasyarat:** `03_ERD_DATA_FLOW.md`.
> **Aturan modul ini:** **tidak ada rumus baru dan tidak ada penyederhanaan yang
> mengubah makna.** Semua simbol diambil dari proposal. Temuan ketidaklengkapan
> dicatat di §4.6, bukan ditambal.

---

## Peta empat blok

```
A. MODEL OBSERVASI        B. CUSUM DUA ARAH        C. AMBANG ADAPTIF        D. PETA AKSI
   probe → bad → pola       S↓ / S↑ + LLR             h↓ , h↑ dari biaya      status → rasio
   → q0, q1 → LLR           → transisi status        + headroom H            → bucket + remap
        │                        │                        │                       │
        └──── masukan ───────────┴──── keluaran: STATUS ──┴── keputusan: BOBOT ───┘
```

---

# A. Model Observasi dan LLR

## A.1 Aturan sampel buruk

**Tujuan matematis:** mengubah satu pengukuran kontinu (RTT) dan satu peristiwa
diskret (hilang) menjadi satu bit yang bisa dihitung.

**Rumus** [F, 2.5.3]:

```
b(k,g) = 1(hilang_k,g)  ∨  1( RTT_k,g − med₃₀(RTT_g) > 30 ms )
```

| Simbol | Arti |
|---|---|
| `k` | indeks siklus |
| `g` | indeks target (g = 1, 2) |
| `b(k,g)` | bit buruk untuk target g pada siklus k (1 = buruk) |
| `med₃₀` | median bergulir 30 sampel terakhir **per target** |
| `30 ms` | ambang penyimpangan RTT |

**Asal asumsi** [F]: median bergulir dipakai agar ambang menyesuaikan diri dengan
level RTT dasar tiap target (1.1.1.1 vs 8.8.8.8 bisa berbeda baseline), sehingga
yang dideteksi adalah **penyimpangan**, bukan RTT absolut.

> **Koreksi penting yang sudah masuk ke proposal** [F, 2.5.3 hlm 21]: jendela
> median yang benar adalah **900 detik**, bukan 30 sampel. Teks menyebut "median
> bergulir 900 detik terakhir (sekitar 150 siklus pada Δt = 6 detik)". Rumus
> `med₃₀` di atas adalah notasi ringkas; makna operasionalnya = median 900 s.

## A.2 Pola pengamatan

```
y_k = ( b(k,1) , b(k,2) )   ∈ { 00, 10, 01, 11 }
```

**Mengapa pola, bukan rata-rata?** Karena dua target memberi informasi **asal
gangguan** [F, 2.5.3]:
- **kedua** target buruk → gangguan pada **sisi jalur** (memengaruhi semua target);
- **satu** target buruk → lebih sering gangguan pada **sisi target**.

Ini yang membuat model bisa membedakan "jalur saya rusak" dari "server 8.8.8.8
sedang bermasalah".

## A.3 Dua distribusi: normal (q₀) dan degradasi (q₁)

**Rumus** [F, 2.5.3]:

```
q₁(y) = p₁ · 1{y = 11} + (1 − p₁) · q₀(y)
```

| Simbol | Arti |
|---|---|
| `q₀(y)` | peluang pola y pada kondisi **normal** (dikalibrasi dari jendela berlabel) |
| `q₁(y)` | peluang pola y pada kondisi **terdegradasi** |
| `p₁` | peluang tambahan bahwa **kedua** target buruk bersamaan akibat degradasi jalur |
| `1{·}` | indikator: 1 bila kondisi benar, 0 bila salah |

**Cara membaca rumus ini** (ini yang paling sering salah dijelaskan):

> Degradasi **tidak** mengganti seluruh distribusi. Ia hanya **menambah massa
> peluang pada pola "11"** sebesar p₁, dan sisanya (1 − p₁) tetap mengikuti
> pola normal. Artinya: pada kondisi degradasi, sebagian sampel masih normal —
> persis seperti kenyataan (degradasi Starlink jarang 100 %).

**Asal p₁** [F, 2.5.3]: diestimasi empiris dari laju bit buruk pada **siklus
berat**, yaitu siklus dengan kehilangan paket ≥ 50 % atau RTT > median + 100 ms.
Nilai **p₁ = 0,25** pada Tabel 6 berkedudukan sebagai **nilai model awal**,
bukan hasil final.

## A.4 LLR (log-likelihood ratio)

**Tujuan matematis:** mengubah pola menjadi **kekuatan bukti** — seberapa jauh
pola itu lebih mungkin muncul saat degradasi dibanding saat normal.

**Rumus** [F, 2.5.3]:

```
ℓ(y) = ln( q₁(y) / q₀(y) )
```

Tanda dan maknanya:

| ℓ | Arti | Pengaruh pada CUSUM |
|---|---|---|
| **positif besar** | pola ini kuat menandakan degradasi | menaikkan S↓ (bukti degradasi) |
| **negatif kecil** | pola ini justru menandakan normal | menurunkan S↓ (bukti pudar) |

### Contoh perhitungan dengan angka proposal

Ambil jalur **LEO (Starlink)**, q₀ dari Tabel 5, p₁ = 0,25.

**Langkah 1 — hitung q₁(11):**

```
q₁(11) = 0,25 + (0,75)(0,0006) = 0,25 + 0,00045 = 0,25045
```

**Langkah 2 — hitung ℓ(11):**

```
ℓ(11) = ln(0,25045 / 0,0006) = ln(417,4) ≈ 6,03 nat
```

**Langkah 3 — hitung ℓ untuk pola lain, misal "10":**

```
q₁(10) = (0,75)(0,0056) = 0,0042
ℓ(10)  = ln(0,0042 / 0,0056) = ln(0,75) ≈ −0,288 nat
```

Perhatikan: **ℓ(10) = ℓ(01) = ln(0,75) = −0,288** untuk semua pola non-11 —
karena faktor (1 − p₁) = 0,75 membatalkan q₀ di pembilang dan penyebut. Inilah
sebabnya proposal menyebut "LLR setiap siklus hanya bernilai **dua kemungkinan**"
[F, 2.5.3], dan sebabnya perhitungannya ringan.

| Jalur | ℓ(11) [F, Tabel 6] | ℓ(lainnya) |
|---|---|---|
| LEO (Starlink) | **6,11** | **−0,288** |
| FO | **8,18** | **−0,288** |

> **Catatan kejujuran angka** [I]: hitung ulang dari q₀ 4-desimal Tabel 5 memberi
> 6,03 (LEO) dan 7,82 (FO). Nilai 6,11 / 8,18 pada Tabel 6 konsisten bila
> perhitungan memakai q₀ **tanpa pembulatan** (q₀,₁₁ ≈ 0,000556 untuk LEO).
> Selisih ~1 % ini **bukan kesalahan**, melainkan efek pembulatan tabel — tetapi
> Anda harus bisa menjelaskannya bila ditanya "coba hitung ulang".

**Hubungan dengan keputusan:** satu sampel "11" memberi bukti **+6,11**, sedangkan
satu sampel normal hanya mengurangi **−0,288**. Perbandingan 21 : 1 inilah
"asimetri informasi" [F, 1.2.7] yang membuat pemulihan secara alami lebih lambat
daripada evakuasi — bahkan sebelum asimetri biaya ditambahkan.

### Varian per pola (yang dipakai kolektor)

[F, 2.5.3] Kolektor juga memakai varian yang menghitung ℓ per **jumlah bit buruk** `b`:

```
ℓ(b) = b · ln(q₁/q₀) + (M − b) · ln( (1−q₁)/(1−q₀) ),   b = 0, 1, 2
```

Varian dua nilai tetap tersedia, dan **mode yang dipakai dicatat** pada setiap
keluaran. Ini penting untuk replikasi: tanpa mencatat mode, hasil tidak dapat
direproduksi.

---

# B. CUSUM Dua Arah

## B.1 Mengapa dua arah

Satu statistik CUSUM hanya bisa mendeteksi **satu jenis perubahan**. Di sini ada
dua perubahan yang harus dideteksi [F, 1.2.7]:
- **degradasi** (SEHAT → buruk) → statistik **S↓**;
- **pemulihan** (DIEVAKUASI → sehat) → statistik **S↑**.

## B.2 Rumus pembaruan

**Rumus** [F, 2.5.3]:

```
S↓(k) = max( 0 , S↓(k−1) + ℓ(y_k) )
S↑(k) = max( 0 , S↑(k−1) − ℓ(y_k) )
```

| Simbol | Arti |
|---|---|
| `S↓` | akumulasi bukti **degradasi** (aktif saat jalur SEHAT) |
| `S↑` | akumulasi bukti **pemulihan** (aktif saat jalur DIEVAKUASI) |
| `max(0, ·)` | **batas bawah nol** — bukti lama tidak menumpuk tanpa batas |

**Mengapa `max(0, ·)` penting** [F, 1.2.7]: tanpa batas bawah, rangkaian sampel
baik yang panjang akan membuat statistik sangat negatif, sehingga perubahan
buruk di masa depan butuh waktu lama untuk "mengejar". Dengan nol, CUSUM
**melupakan** bukti yang sudah tidak relevan.

**Mengapa S↑ memakai tanda minus:** karena ℓ(y) positif berarti *degradasi*.
Untuk mendeteksi **pemulihan**, bukti yang benar adalah sampel **normal** —
yang ℓ-nya negatif. Membalik tanda membuat "bukti pemulihan" tumbuh ketika
muncul sampel baik.

## B.3 Aturan transisi

[F, 2.5.3]

```
SEHAT       → DIEVAKUASI   ketika  S↓(k) ≥ h↓     (lalu KEDUA statistik di-reset)
DIEVAKUASI  → SEHAT        ketika  S↑(k) ≥ h↑     (lalu KEDUA statistik di-reset)
```

Dua hal yang sering ditanya:

1. **Mengapa reset keduanya?** Karena setelah transisi, bukti lama tidak lagi
   relevan untuk arah baru. Reset satu saja akan membawa "sisa bukti" yang
   bisa memicu transisi balik palsu [F, 2.5.3, koreksi S5].
2. **Mengapa tidak ada transisi lain?** Karena hanya ada dua status per jalur
   (SEHAT / DIEVAKUASI) [F, Tabel 4]. Tiga jalur menghasilkan 2³ = 8 kombinasi,
   tetapi status **tiap jalur** tetap biner.

## B.4 Tunda deteksi (pendekatan Lorden)

**Rumus** [F, 2.5.3]:

```
τ ≈ ( h / D ) · Δt ,    D↓ = KL(q₁ ‖ q₀) ,    D↑ = KL(q₀ ‖ q₁)
```

| Simbol | Arti |
|---|---|
| `τ` | tunda deteksi rata-rata (detik) |
| `h` | ambang |
| `D` | divergensi Kullback–Leibler antara kedua distribusi (nat per siklus) |
| `Δt` | periode siklus (detik) |

**Mengapa D↓ ≠ D↑** — ini inti "asimetri informasi" [F, 1.2.7]. KL bersifat
**tidak simetris**: KL(q₁‖q₀) ≠ KL(q₀‖q₁). Karena distribusi degradasi punya
"ekor" di pola 11, sedangkan distribusi normal sangat terkonsentrasi di 00,
maka bukti degradasi jauh lebih kuat daripada bukti pemulihan.

### Contoh perhitungan dengan angka proposal

Ambil **h = 24,5** (ambang terkalibrasi Tabel 6) dan **Δt = 2,3 detik**
(nilai yang dipakai saat tabel itu dihitung [F, 2.5.3]).

| Jalur | D↓ | D↑ | τ evakuasi | τ pemulihan | Rasio |
|---|---|---|---|---|---|
| LEO | 1,31 | 0,28 | (24,5/1,31)·2,3 ≈ **43 s** | (24,5/0,28)·2,3 ≈ **197 s** | ≈ 4,6× |
| FO | 1,83 | 0,29 | (24,5/1,83)·2,3 ≈ **31 s** | (24,5/0,29)·2,3 ≈ **195 s** | ≈ 6,3× |

**Bacaan hasil** [F, 2.5.3]: dengan **ambang yang sama pun**, pemulihan butuh
4–6 kali lebih lama daripada evakuasi. Itu sebabnya proposal menyebut asimetri
informasi "bersifat bawaan" — dan tugas §C adalah **menambah atau mengurangi**
asimetri itu sesuai biaya.

> **Catatan** [F]: nilai τ di Tabel 6 dihitung dengan Δt = 2,3 s. Pada kolektor
> baseline Δt ≈ 6 s, sehingga nilai absolutnya **diskalakan** (τ sebanding Δt)
> dan dihitung ulang pada tahap Simulation Prototyping. Jangan menyebut 43 detik
> sebagai angka final.

---

# C. Penentuan Ambang Adaptif (inti novelty)

## C.1 Dari mana rumusnya

**Fungsi objektif** [F, 2.5.4]: meminimalkan **biaya harapan per siklus**, yang
terdiri atas dua suku yang berlawanan:

```
Biaya harapan ≈ (C_salah × laju alarm palsu) + (C_tunda × tunda deteksi)
                    ↑ mahal bila ambang kecil      ↑ mahal bila ambang besar
```

Dengan ARL alarm palsu ≈ e^h siklus dan tunda ≈ h/D siklus [F, 2.5.4], maka
menurunkan h menaikkan alarm palsu tetapi memotong tunda; menaikkan h berlaku
sebaliknya. Optimumnya ada di tengah.

**Hasil turunan orde-pertama** [F, 2.5.4]:

```
h* ≈ ln( (C_salah · D) / (ν · Δt · C_tunda) )
```

| Simbol | Arti | Satuan |
|---|---|---|
| `C_salah` | biaya **satu** keputusan salah | (biaya) |
| `C_tunda` | biaya **setiap siklus** penundaan | (biaya/siklus) |
| `ν` | laju kejadian perubahan **nyata** | per detik |
| `D` | divergensi KL arah yang bersangkutan | nat/siklus |
| `Δt` | periode siklus | detik |

**Cara membaca rumus** — ini yang harus Anda bisa jelaskan tanpa melihat:
- `C_salah` **naik** → h* **naik** (jangan mudah salah → butuh bukti lebih banyak);
- `C_tunda` **naik** → h* **turun** (menunggu mahal → bertindak lebih cepat);
- `D` **naik** → h* **naik** (bukti per sampel kuat → boleh menuntut bukti lebih
  banyak untuk alarm palsu yang sama);
- `ν` **naik** → h* **turun** (perubahan sering terjadi → jangan terlalu kaku).

**Sifat penting** [I]: `h*` bergantung pada **logaritma** rasio biaya. Artinya
perubahan biaya 10× hanya menggeser ambang sekitar 2,3 nat — cukup stabil,
tidak liar. Ini argumen kuat melawan tuduhan "adaptif = tidak stabil".

## C.2 Dua ambang, dua struktur biaya

[F, 2.5.4] Kedua arah punya karakteristik berlawanan, maka masing-masing
memperoleh ambang sendiri.

### Evakuasi (SEHAT → DIEVAKUASI)

| Suku | Isi | Perilaku terhadap H |
|---|---|---|
| **C_salah** | kapasitas jalur sehat yang **menganggur** selama evakuasi palsu | **kecil** bila headroom H **besar** |
| **C_tunda** | λ·w·Δt koneksi baru per siklus yang dikirim ke jalur terdegradasi | tidak bergantung H |

### Pemulihan (DIEVAKUASI → SEHAT)

| Suku | Isi | Perilaku |
|---|---|---|
| **C_salah** | koneksi yang **tertambat** di jalur yang ternyata masih buruk, sebanding `λ·w·E[min(L, G)]` (L = umur koneksi, G = sisa degradasi) | **besar** bila L panjang |
| **C_tunda** | kapasitas sehat yang **tertahan** per siklus | sebanding kapasitas tertahan |

**Mengapa pemulihan harus lebih hati-hati** [F, 1.2.9 + 2.5.4]:
kesalahan pemulihan "menambatkan" koneksi **sepanjang umur koneksi** (bisa
menit-an), sedangkan kesalahan evakuasi hanya "menahan" kapasitas **selama satu
siklus** keputusan. Asimetri waktu inilah sumber asimetri biaya.

## C.3 Peran headroom β(H) — bagian yang paling sering ditanya

[F, 2.5.4]:

> "Ambang diperbarui pada loop lambat sesuai H yang terukur: ketika kapasitas
> melimpah, pemulihan dibuat jauh lebih hati-hati daripada evakuasi; ketika
> kapasitas langka, bobot kapasitas tertahan **β(H)** membesar sehingga
> **asimetri mengecil secara otomatis**."

Logikanya:

```
H besar  (kapasitas melimpah) → menahan kapasitas itu MURAH
                              → boleh konservatif saat memulihkan
                              → asimetri BESAR  (h↑ >> h↓)

H kecil  (kapasitas langka)   → menahan kapasitas itu MAHAL
                              → tidak boleh terlalu lama menahan
                              → asimetri KECIL  (h↑ mendekati h↓)
```

### Bukti empirisnya (bukan sekadar intuisi)

[F, 2.5.4 + Gambar 10] Data studi pendahuluan memperlihatkan titik lutut kurva
E–U **bergeser** menurut kondisi:

| Kondisi | Rasio h↑/h↓: 1 → 4 | Akibat pada U |
|---|---|---|
| Sesi 13 Nov (degradasi panjang) | E: 1,53 % → **0,18 %**; transisi 16,9 → 1,6/jam | — |
| Sesi 25 Nov (episode singkat) | E: 1,69 % → **1,60 %** (nyaris tak turun) | **U: 3,2 % → 12,0 %** |
| Gabungan 5 sesi | E: 0,90 % → 0,85 % (jenuh setelah rasio 2) | U: 3,5 % → 8,7 % |

**Bacaan:** pada episode singkat, menaikkan asimetri **tidak lagi membeli**
penurunan E, tetapi **tetap membayar** dengan U. Jadi asimetri besar hanya
rasional ketika degradasi panjang. Karena kondisi berubah, asimetri harus
**adaptif** — inilah bukti empiris untuk klaim novelty [I].

## C.4 Yang perlu Anda akui jujur

| Hal | Status |
|---|---|
| Bentuk eksplisit β(H) | **Belum dituliskan** di proposal. 2.5.4 menyebut β(H) sebagai "bobot kapasitas tertahan yang membesar", tetapi tidak memberi rumus. [I] Siapkan jawaban: "bentuk fungsional β(H) ditetapkan pada tahap Simulation Prototyping; yang diklaim pada proposal adalah **arah** pengaruhnya dan mekanisme pembaruannya di loop lambat." |
| Nilai C_salah, C_tunda | Belum ada angka; masih simbolik. [F] |
| Kalibrasi ν | Belum ada prosedur eksplisit. [F] |

Ini tiga pertanyaan yang **pasti** muncul; jawab dengan rencana, bukan dengan
mengarang rumus di tempat.

---

# D. Peta Aksi dan Kuantisasi

## D.1 Kapan dihitung

[F, 2.5.5] **Hanya saat transisi status** (berbasis kejadian), bukan setiap
siklus. Konsekuensinya langsung: F rendah tanpa mengorbankan deteksi.

## D.2 Tiga aturan peta aksi

[F, 2.5.5] Bobot target `w` diturunkan dari bobot nominal `w₀` (mis. sebanding
kapasitas kontrak):

| # | Kondisi | Aturan | Alasan |
|---|---|---|---|
| 1 | Starlink dievakuasi | porsi → **FO** | SRLG: SL-A dan SL-B berbagi risiko |
| 2 | FO dievakuasi | porsi → Starlink sehat, **proporsional** | FO tidak berbagi risiko dengan LEO |
| 3 | semua dievakuasi | **pertahankan** bobot nominal | tidak ada alternatif lebih baik |

**Mengapa aturan 1 begitu penting** [F, 1.2.9 + hlm 4]: peluang Starlink B ikut
buruk ketika A buruk = **0,57–0,78** (gabungan 0,64, ≈ 86× peluang dasarnya).
Memindahkan beban A → B berarti memindahkan masalah, bukan menyelesaikannya.

## D.3 Kuantisasi dan minimal-remap

**Masalah:** bobot target kontinu, tetapi PCC hanya bisa merealisasikan rasio
dalam kelipatan 1/N (N = jumlah kelompok hash).

**Rumus** [F, 2.5.5 — dinyatakan sebagai aturan pemilihan, bukan persamaan tertutup]:

```
pilih pemetaan m*  yang  meminimalkan  Σ_kelompok  1{ kelompok berubah }
                       dengan kendala  jumlah kelompok per jalur ≈ w_j × N
```

[I] Proposal menyatakannya secara verbal ("memilih pemetaan yang paling sedikit
mengubah kelompok dari pemetaan sebelumnya"), bukan sebagai rumus eksplisit.
Sebutkan itu apa adanya bila ditanya.

### Contoh perhitungan dengan N = 3 (angka proposal)

[F, 2.5.5]

```
Keadaan awal (nominal 1:1:1):
   kelompok 0 → FO
   kelompok 1 → SL-A
   kelompok 2 → SL-B

Starlink A DIEVAKUASI:
   kelompok 1 → FO        ← HANYA satu kelompok berubah
   Hasil: FO = 2/3 , SL-A = 0 , SL-B = 1/3
   Perubahan pemetaan = 1
```

**Bandingkan dengan cara naif** (rehash semua): kalau semua koneksi di-rehash
ulang menurut rasio baru, koneksi yang seharusnya tetap di FO/SL-B pun bisa
berpindah → F meledak dan koneksi lama terputus.

> Inilah alasan **minimal-remap**: yang berubah hanya kelompok yang **harus**
> berubah. Koneksi lama tetap di jalurnya karena tambatan NAT [F, 2.5.5].

## D.4 Realisasi pada dua platform

| Platform | Operasi | Perintah/konsep |
|---|---|---|
| **RouterOS (PCC)** | ubah routing mark aturan mangle untuk kelompok terkait: `per-connection-classifier 3/0, 3/1, 3/2` | tulis hanya bila pemetaan berubah [F, 2.5.5] |
| **nftables (Linux)** | perbarui peta `numgen`/`jhash` ke tanda rute | operasi setara, pembanding netral-vendor [F, 2.5.5] |

**Poin jawaban:** "N = 3 hanyalah contoh; N adalah parameter yang bisa
diperbesar. Semakin besar N, semakin halus rasio yang bisa dicapai, tetapi
semakin banyak kelompok yang perlu dikelola." [I]

---

## 4.6 Temuan: bagian formulasi yang belum lengkap dalam dokumen

Dicatat apa adanya; **tidak** saya tambal.

| # | Bagian | Kekurangan | Dampak |
|---|---|---|---|
| F1 | 2.5.4 | β(H) disebut tetapi **tanpa bentuk fungsional** | pembaca tidak bisa menghitung h↑ dari H |
| F2 | 2.5.4 | C_salah, C_tunda, ν hanya simbolik (tanpa satuan/nilai) | tidak dapat direplikasi tanpa asumsi |
| F3 | 2.5.5 | aturan minimal-remap verbal, bukan rumus | sulit diverifikasi formal |
| F4 | 2.5.3 | notasi `med₃₀` pada rumus vs "median 900 detik" pada teks | perlu penjelasan agar tidak dianggap salah |
| F5 | 2.5.3 | nomor persamaan tidak berurutan eksplisit di teks | menyulitkan rujukan silang saat seminar |

> **Cara aman menyampaikan:** "Kelima hal ini saya identifikasi sebagai
> penyempurnaan tahap implementasi; formulasi yang ada sudah cukup untuk
> menjalankan algoritma, dan saya siap menjelaskan asumsi yang saya pakai."

---

## Ringkasan inti

| Blok | Satu kalimat |
|---|---|
| **A** | Pola 2-bit → LLR 2 nilai; satu sampel buruk bernilai +6,11, satu sampel normal −0,288 |
| **B** | Dua statistik dengan batas nol; transisi saat melewati ambang; reset keduanya |
| **C** | h* = ln(C_salah·D / (ν·Δt·C_tunda)); arah evakuasi & pemulihan punya biaya berbeda; β(H) mengecilkan asimetri saat kapasitas langka |
| **D** | Status → bobot (SRLG-aware) → kuantisasi N kelompok → ubah sesedikit mungkin |

## Hubungan dengan penelitian Anda

Blok **C** adalah novelty; blok **A, B, D** adalah alat dan penerjemah. Kalau
penguji bertanya "mana rumus Anda?", jawabannya **satu**: turunan h* di 2.5.4
beserta perlakuan dua arahnya — bukan CUSUM, bukan LLR.

---

## Cek pemahaman

1. Hitung ℓ(11) untuk FO dari q₀ = 0,0001 dan p₁ = 0,25. Bandingkan dengan 8,18
   pada Tabel 6, dan jelaskan mengapa berbeda.
2. Mengapa S↑ memakai **minus** ℓ, sedangkan S↓ memakai **plus** ℓ?
3. Mengapa KL(q₁‖q₀) ≠ KL(q₀‖q₁), dan apa akibat praktisnya bagi τ pemulihan?
4. Jika C_tunda naik 10×, berapa pergeseran h*? (Petunjuk: sifat logaritma.)
5. Dengan N = 3 dan FO dievakuasi, berapa kelompok yang berubah, dan ke mana
   dialihkan?

<details>
<summary>Kunci ringkas</summary>

1. q₁(11) = 0,25 + 0,75(0,0001) = 0,250075; ℓ = ln(0,250075/0,0001) = ln(2500,75)
   ≈ **7,82**. Tabel 6 menulis 8,18 karena memakai q₀ tanpa pembulatan
   (≈ 7,0×10⁻⁵). Selisih = efek pembulatan, bukan galat konsep.
2. ℓ positif = bukti degradasi (menaikkan S↓). Bukti pemulihan adalah sampel
   normal, yang ℓ-nya negatif; membalik tanda membuat S↑ tumbuh saat muncul
   sampel baik.
3. KL tidak simetris. Distribusi degradasi punya massa besar di pola 11,
   distribusi normal sangat terkonsentrasi di 00 → bukti degradasi jauh lebih
   kuat → D↓ > D↑ → τ pemulihan jauh lebih lama pada ambang sama.
4. h* turun sebesar ln(10) ≈ **2,3 nat** (karena h* memuat ln(C_salah/C_tunda)).
   Perubahan biaya besar hanya menggeser ambang sedikit — inilah sifat stabil
   yang bisa Anda tonjolkan.
5. FO dievakuasi → porsinya dibagi ke Starlink yang **sehat** secara proporsional
   (aturan 2). Dengan N = 3 dan dua SL sehat, kelompok FO dialihkan ke keduanya;
   jumlah kelompok yang berubah = 1 (kelompok milik FO).

</details>
